-- Extend the existing first-party library without touching users, sessions or grants.
DO $catalog$
DECLARE
  target regprocedure := 'public.dy_arcade_library(text,text,integer,uuid)'::regprocedure;
  definition text := pg_get_functiondef(target);
  original constant text := $old$p_game = any(array['ar3na','snowlight','hexfold','cross-world-overdrive','mosswake','a-rockets-intensity-arena','yeti-brawl','block-battler','xero','pocket-bellworks','flipper-riot','brassroot-hallow','klay-karts','allsport-anarchy','avalanca','a-rockets-intensity','sixfold-klondike','combined-arms','snowball-showdown','ar3na-all-stars','arena-circuit-gb','ar3na-circuit-nes','carnival-collision','cornerfall-chaos-circuit','deathwish-the-hour','desktop-daydream','dillingham-salmon-run','house-of-wilds','ex-can-spray-the-great-lid-off','harvest-havoc','harvest-home','heartpost','hope-and-despair-the-cruet','kingdom-kitty-ii','kingdom-kitty-fold-and-behold','lantern-run','mana','mannequin-fighter','midnight-festival','mikeyland','moly-bart-skid-the-lost-spring','penpals-postcards-after-dark','pocket-pandemonium','punk-skeleton-the-last-nerve','riggins','riggins-and-the-borrowed-sun','schmuck-deluxe','splinter-fuse-break-the-plan','the-missing-last-call','tidebreak-desktop-platformer','winter-gift-run','witching-hour','xero-endless-city-retro'])$old$;
  updated constant text := $new$p_game = any(array['ar3na','snowlight','hexfold','cross-world-overdrive','mosswake','a-rockets-intensity-arena','yeti-brawl','block-battler','xero','pocket-bellworks','flipper-riot','brassroot-hallow','klay-karts','allsport-anarchy','avalanca','a-rockets-intensity','sixfold-klondike','combined-arms','snowball-showdown','ar3na-all-stars','arena-circuit-gb','ar3na-circuit-nes','carnival-collision','cornerfall-chaos-circuit','deathwish-the-hour','desktop-daydream','dillingham-salmon-run','house-of-wilds','ex-can-spray-the-great-lid-off','harvest-havoc','harvest-home','heartpost','hope-and-despair-the-cruet','kingdom-kitty-ii','kingdom-kitty-fold-and-behold','lantern-run','mana','mannequin-fighter','midnight-festival','mikeyland','moly-bart-skid-the-lost-spring','penpals-postcards-after-dark','pocket-pandemonium','punk-skeleton-the-last-nerve','riggins','riggins-and-the-borrowed-sun','schmuck-deluxe','splinter-fuse-break-the-plan','the-missing-last-call','tidebreak-desktop-platformer','winter-gift-run','witching-hour','xero-endless-city-retro','mothlight-commons','sixfold-genesis','chainfall','ar3na-foosball-circuit','lastlight-battery','blackout-salvage','quadrift-gravity-riot','comet-kettle','rubberband-frenzy','yeti-below','odd-fixes','nexus-wars','pocket-patch','bottled-tuesdays','parcel-junction','clock-out-ghost-in'])$new$;
BEGIN
  IF position(updated in definition) > 0 THEN RETURN; END IF;
  IF position(original in definition) = 0 OR has_function_privilege('anon',target,'execute')
    OR (SELECT prosecdef FROM pg_proc WHERE oid=target) THEN
    RAISE EXCEPTION 'Arcade library changed, recheck the current catalog and access settings.';
  END IF;
  EXECUTE replace(definition,original,updated);
END
$catalog$;
