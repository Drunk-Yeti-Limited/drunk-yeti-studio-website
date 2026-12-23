begin;
create or replace function dy_private.frostpass_status_for(u uuid) returns jsonb language plpgsql stable security definer set search_path='' as $$
declare s dy_private.subscriptions%rowtype;g dy_private.frostpass_gifts%rowtype;
 billing_ok boolean;gift_ok boolean;held boolean;expiry timestamptz;begin
 select * into s from dy_private.subscriptions where player_id=u order by livemode desc,(status='active' and paid and period_end>now()) desc,verified_at desc limit 1;
 select * into g from dy_private.frostpass_gifts where player_id=u and revoked_at is null and ends_at>now() order by (starts_at<=now()) desc,starts_at asc limit 1;
 held:=exists(select 1 from dy_private.payment_holds where player_id=u);
 billing_ok:=coalesce(s.livemode and s.status='active' and s.paid and s.period_end>now() and s.verified_at>now()-interval '15 minutes',false) and not held;
 gift_ok:=coalesce(g.starts_at<=now() and g.ends_at>now(),false) and not held;
 expiry:=greatest(case when billing_ok then least(s.period_end,s.verified_at+interval '15 minutes') else now() end,case when gift_ok then least(g.ends_at,now()+interval '15 minutes') else now() end);
 return jsonb_build_object('schema_version',1,'active',billing_ok or gift_ok,'status',case when gift_ok and not billing_ok then 'active' else coalesce(s.status,'none') end,
 'paid',coalesce(s.paid,false),'test',coalesce(not s.livemode,false) and not gift_ok,
 'source',case when billing_ok and gift_ok then 'subscription_and_gift' when billing_ok then 'subscription' when gift_ok then 'gift' else 'none' end,
 'period_end',case when gift_ok and not billing_ok then g.ends_at else s.period_end end,
 'cancel_at_period_end',case when gift_ok and not billing_ok then true else coalesce(s.cancel_at_period_end,false) end,
 'gift_starts_at',g.starts_at,'gift_ends_at',g.ends_at,'gift_active',gift_ok,
 'verified_at',case when gift_ok then now() else s.verified_at end,'valid_until',expiry,'refresh_after_seconds',300,'can_manage',s.stripe_id is not null);
end $$;

revoke all on function dy_private.frostpass_status_for(uuid) from public, anon, authenticated;

create or replace function public.dy_subscription_status()
returns jsonb language sql stable security definer set search_path = '' as $$
  select dy_private.frostpass_status_for(public.dy_require('account_read'))
$$;

create table if not exists dy_private.sdk_stat_metrics (
  app_id text not null references public.dy_apps(id) on delete cascade,
  metric text not null check (metric ~ '^[a-z][a-z0-9_]{0,39}$'),
  maximum integer not null check (maximum between 0 and 1000000000),
  primary key (app_id, metric)
);

create table if not exists dy_private.sdk_stat_events (
  app_id text not null references public.dy_apps(id) on delete cascade,
  player_id uuid not null references auth.users(id) on delete cascade,
  event_id uuid not null,
  metric text not null,
  metric_value integer not null,
  recorded_at timestamptz not null default now(),
  primary key (app_id, player_id, event_id)
);
create index if not exists sdk_stat_events_player_time
  on dy_private.sdk_stat_events (app_id,player_id,recorded_at desc);
alter table dy_private.sdk_stat_metrics enable row level security;
alter table dy_private.sdk_stat_events enable row level security;
revoke all on dy_private.sdk_stat_metrics, dy_private.sdk_stat_events from public, anon, authenticated;

create or replace function public.dy_sdk_frostpass()
returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare
  player uuid := public.dy_require('frostpass_read');
  membership jsonb;
begin
  if nullif(auth.jwt()->>'client_id', '') is null then
    raise insufficient_privilege using message = 'A registered game client is required.';
  end if;
  membership := dy_private.frostpass_status_for(player);
  return jsonb_build_object('schema_version', 1, 'active', membership->'active',
    'valid_until', membership->'valid_until');
end
$$;

create or replace function public.dy_sdk_record_stat(p_event uuid, p_metric text, p_value integer)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare
  player uuid := public.dy_require('stats_write');
  client text := nullif(auth.jwt()->>'client_id', '');
  game text;
  limit_value integer;
  seen dy_private.sdk_stat_events%rowtype;
begin
  if client is null then
    raise insufficient_privilege using message = 'A registered game client is required.';
  end if;
  select id into game from public.dy_apps
    where oauth_client_id = client and enabled and 'stats_write' = any(scopes);
  if game is null then
    raise insufficient_privilege using message = 'This game cannot send statistics.';
  end if;
  if p_event is null or p_metric is null or p_value is null then
    raise invalid_parameter_value using message = 'An event ID, metric and value are required.';
  end if;
  perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended(game || ':' || player::text, 736));
  select * into seen from dy_private.sdk_stat_events
    where app_id = game and player_id = player and event_id = p_event;
  if found then
    if seen.metric <> p_metric or seen.metric_value <> p_value then
      raise unique_violation using message = 'This event ID was used with different data.';
    end if;
    return jsonb_build_object('ok', true, 'duplicate', true, 'eventId', p_event);
  end if;
  select maximum into limit_value from dy_private.sdk_stat_metrics
    where app_id = game and metric = p_metric;
  if limit_value is null then
    raise insufficient_privilege using message = 'This metric is not approved for the game.';
  end if;
  if p_value < 0 or p_value > limit_value then
    raise invalid_parameter_value using message = 'The value is outside the approved metric range.';
  end if;
  if (select count(*) from dy_private.sdk_stat_events
      where app_id = game and player_id = player and recorded_at >= now() - interval '24 hours') >= 100 then
    raise program_limit_exceeded using message = 'The daily game stat limit was reached.';
  end if;
  insert into dy_private.sdk_stat_events(app_id, player_id, event_id, metric, metric_value)
    values (game, player, p_event, p_metric, p_value);
  return jsonb_build_object('ok', true, 'duplicate', false, 'eventId', p_event);
end
$$;

revoke all on function public.dy_sdk_frostpass(), public.dy_sdk_record_stat(uuid,text,integer)
  from public, anon, authenticated;
grant execute on function public.dy_sdk_frostpass(), public.dy_sdk_record_stat(uuid,text,integer) to authenticated;
commit;
