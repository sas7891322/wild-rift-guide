-- Test only. Synthetic UUIDs; whole transaction rolled back.
begin;
insert into auth.users(id,aud,role,email,email_confirmed_at,created_at,updated_at)
values ('b0c019aa-366a-4bed-9a14-519e00000001','authenticated','authenticated','rc19-a@example.invalid',now(),now(),now()),
 ('b0c019aa-366a-4bed-9a14-519e00000002','authenticated','authenticated','rc19-b@example.invalid',now(),now(),now());
set local role authenticated;
select set_config('request.jwt.claim.sub','b0c019aa-366a-4bed-9a14-519e00000001',true);
select set_config('request.jwt.claims','{"sub":"b0c019aa-366a-4bed-9a14-519e00000001","role":"authenticated","is_anonymous":false}',true);
do $test$
declare aid uuid; n int;
begin
 insert into public.player_posts(display_name,riot_id,server,rank,primary_role,wanted_roles,mode,online_time,note) values('RC19 test A','DemoA#0000','tw','diamond','duo',array['support'],'duoRank','evening','synthetic A') returning id into aid;
 if aid is null or public.wrg_player_my_post_id() is distinct from aid then raise exception 'A owner id lookup failed'; end if;
 perform set_config('wrg.qa.a',aid::text,true);
 begin
  insert into public.player_posts(display_name,riot_id,server,rank,primary_role,wanted_roles,mode,online_time,note) values('duplicate','DemoA#0001','tw','diamond','duo',array['support'],'duoRank','evening','synthetic A');
  raise exception 'Duplicate unexpectedly allowed';
 exception when unique_violation then null; end;
 begin
  insert into public.player_reports(post_id,reason) values(aid,'spam'); raise exception 'Self report unexpectedly allowed';
 exception when insufficient_privilege then null; end;
 begin
  execute 'select user_id from public.player_posts limit 1'; raise exception 'Owner UUID unexpectedly exposed';
 exception when insufficient_privilege then null; end;
 begin
  update public.player_posts set status='hidden' where id=aid; raise exception 'Status update unexpectedly allowed';
 exception when insufficient_privilege then null; end;
 update public.player_posts set note='synthetic A edited' where id=aid;
 get diagnostics n=row_count;
 if n<>1 then raise exception 'Owner edit failed'; end if;
end
$test$;
reset role;
set local role authenticated;
select set_config('request.jwt.claim.sub','b0c019aa-366a-4bed-9a14-519e00000002',true);
select set_config('request.jwt.claims','{"sub":"b0c019aa-366a-4bed-9a14-519e00000002","role":"authenticated","is_anonymous":false}',true);
do $test$
declare aid uuid:=current_setting('wrg.qa.a')::uuid; bid uuid; n int;
begin
 if public.wrg_player_my_post_id() is not null then raise exception 'B owner lookup leaked A'; end if;
 select count(id) into n from public.player_posts where id=aid;
 if n<>1 then raise exception 'B cannot read active listing'; end if;
 update public.player_posts set note='foreign' where id=aid;
 get diagnostics n=row_count;
 if n<>0 then raise exception 'Foreign update unexpectedly allowed'; end if;
 delete from public.player_posts where id=aid;
 get diagnostics n=row_count;
 if n<>0 then raise exception 'Foreign delete unexpectedly allowed'; end if;
 insert into public.player_reports(post_id,reason,detail) values(aid,'spam','synthetic report');
 select count(id) into n from public.player_reports where post_id=aid;
 if n<>1 then raise exception 'Reporter own report missing'; end if;
 begin
  insert into public.player_reports(post_id,reason) values(aid,'spam'); raise exception 'Duplicate report unexpectedly allowed';
 exception when unique_violation then null; end;
 begin
  update public.player_reports set resolution='dismissed' where post_id=aid; raise exception 'Report moderation unexpectedly allowed';
 exception when insufficient_privilege then null; end;
 insert into public.player_posts(display_name,riot_id,server,rank,primary_role,wanted_roles,mode,online_time,note) values('RC19 test B','DemoB#0000','tw','emerald','support',array['duo'],'rankTeam','weekend','synthetic B') returning id into bid;
 perform set_config('wrg.qa.b',bid::text,true);
 if public.wrg_player_my_post_id() is distinct from bid then raise exception 'B owner id lookup failed'; end if;
end
$test$;
reset role;
set local role anon;
select set_config('request.jwt.claim.sub','',true);
select set_config('request.jwt.claims','{"role":"anon"}',true);
do $test$
declare aid uuid:=current_setting('wrg.qa.a')::uuid; n int;
begin
 select count(id) into n from public.player_posts where id=aid;
 if n<>1 then raise exception 'Anon active feed failed'; end if;
 begin
  execute 'select user_id from public.player_posts limit 1'; raise exception 'Anon owner UUID exposed';
 exception when insufficient_privilege then null; end;
 begin
  insert into public.player_reports(post_id,reason) values(aid,'spam'); raise exception 'Anon report unexpectedly allowed';
 exception when insufficient_privilege then null; end;
 begin
  perform public.wrg_player_my_post_id(); raise exception 'Anon owner lookup unexpectedly allowed';
 exception when insufficient_privilege then null; end;
end
$test$;
reset role;
update public.player_posts set created_at=now()-interval '20 days',expires_at=now()-interval '1 day' where id=current_setting('wrg.qa.a')::uuid;
update public.player_posts set status='hidden' where id=current_setting('wrg.qa.b')::uuid;
set local role anon;
do $test$
declare n int;
begin
 select count(id) into n from public.player_posts where id in (current_setting('wrg.qa.a')::uuid,current_setting('wrg.qa.b')::uuid);
 if n<>0 then raise exception 'Expired/hidden listing leaked'; end if;
end
$test$;
reset role;
set local role authenticated;
select set_config('request.jwt.claim.sub','b0c019aa-366a-4bed-9a14-519e00000001',true);
select set_config('request.jwt.claims','{"sub":"b0c019aa-366a-4bed-9a14-519e00000001","role":"authenticated","is_anonymous":false}',true);
do $test$
declare aid uuid:=current_setting('wrg.qa.a')::uuid; bid uuid:=current_setting('wrg.qa.b')::uuid; n int; until timestamptz;
begin
 select count(id) into n from public.player_reports where post_id=aid;
 if n<>0 then raise exception 'Other reporters exposed'; end if;
 select count(id) into n from public.player_posts where id=bid;
 if n<>0 then raise exception 'Foreign hidden post leaked'; end if;
 begin
  insert into public.player_reports(post_id,reason) values(bid,'spam'); raise exception 'Report hidden unexpectedly allowed';
 exception when insufficient_privilege then null; end;
 update public.player_posts set note='renewed' where id=aid returning expires_at into until;
 if until < now()+interval '13 days' then raise exception 'Renewal expiry failed'; end if;
 delete from public.player_posts where id=aid;
 get diagnostics n=row_count;
 if n<>1 then raise exception 'Owner delete failed'; end if;
end
$test$;
reset role;
set local role authenticated;
select set_config('request.jwt.claim.sub','b0c019aa-366a-4bed-9a14-519e00000002',true);
select set_config('request.jwt.claims','{"sub":"b0c019aa-366a-4bed-9a14-519e00000002","role":"authenticated","is_anonymous":false}',true);
do $test$
declare bid uuid:=current_setting('wrg.qa.b')::uuid; n int;
begin
 update public.player_posts set note='hidden bypass' where id=bid;
 get diagnostics n=row_count;
 if n<>0 then raise exception 'Hidden update allowed'; end if;
 delete from public.player_posts where id=bid;
 get diagnostics n=row_count;
 if n<>0 then raise exception 'Hidden delete allowed'; end if;
end
$test$;
reset role;
rollback;
select 'RC1.9 role assertions passed; transaction rolled back' as result;
