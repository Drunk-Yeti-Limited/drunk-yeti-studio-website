begin;
create table if not exists dy_private.sdk_callbacks (
  app_id text not null references public.dy_apps(id) on delete cascade,
  callback_url text primary key
    check (char_length(callback_url) <= 500 and callback_url ~ '^https://[[:alnum:]][^[:space:]?#@]*$')
);
alter table dy_private.sdk_callbacks enable row level security;
revoke all on dy_private.sdk_callbacks from public, anon, authenticated;

create or replace function public.dy_sdk_callback_allowed(p_callback text, p_app text default null)
returns boolean language plpgsql stable security definer set search_path = '' as $$
begin
  if nullif(auth.jwt()->>'client_id', '') is not null then return false; end if;
  perform public.dy_require('account_read');
  return exists (
    select 1 from dy_private.sdk_callbacks c join public.dy_apps a on a.id = c.app_id
    where c.callback_url = p_callback and a.enabled and 'sdk_connect' = any(a.scopes)
      and (p_app is null or a.id = p_app)
  );
end
$$;
revoke all on function public.dy_sdk_callback_allowed(text,text) from public, anon, authenticated;
grant execute on function public.dy_sdk_callback_allowed(text,text) to authenticated;
commit;
