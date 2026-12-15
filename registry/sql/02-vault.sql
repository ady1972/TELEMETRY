-- Aggiornamento del registro GOATS esistente. Eseguire come postgres in Supabase SQL Editor.
begin;
create extension if not exists supabase_vault cascade;
do $$
begin
 if exists(select from pg_roles where rolname in ('anon','authenticated')
 and has_schema_privilege(oid,'vault','usage')
 and (has_table_privilege(oid,'vault.decrypted_secrets','select')
 or has_table_privilege(oid,'vault.secrets','select'))) then
 raise exception 'Controllare permessi Vault per anon e authenticated';
 end if;
end $$;
alter table public.goats_rlcd add column if not exists category text
 check(category in ('DEV','BETA','PRODUCTION'));
create table if not exists goats_private.archive (
 serial text primary key references public.goats_rlcd,
 secret_id uuid unique not null
);
revoke all on goats_private.archive from public,anon,authenticated;

create or replace function goats_private.save_code(s text) returns text
language plpgsql set search_path='' as $$
declare c text := replace(gen_random_uuid()::text,'-',''); v uuid;
begin
 select secret_id into v from goats_private.archive where serial=s;
 if found then
  perform vault.update_secret(v,c);
 else
  v:=vault.create_secret(c);
  insert into goats_private.archive values(s,v);
 end if;
 if not exists(select from vault.decrypted_secrets where id=v and decrypted_secret=c) then
  raise exception 'Verifica Vault fallita';
 end if;
 insert into goats_private.codes values(s,sha256(convert_to(c,'UTF8')))
 on conflict(serial) do update set digest=excluded.digest;
 return c;
end $$;
revoke all on function goats_private.save_code(text) from public,anon,authenticated;

create or replace function public.goats_issue(p_mac text) returns jsonb
language plpgsql security definer set search_path='' as $$
declare s text; c text;
begin
 if not public.goats_admin() then raise exception 'Accesso riservato'; end if;
 insert into public.goats_rlcd(mac,category) values(upper(translate(trim(p_mac),':-','')),'DEV') returning serial into s;
 c:=goats_private.save_code(s);
 insert into public.goats_events(serial,event) values(s,'Emissione');
 return jsonb_build_object('serial',s,'code',c);
end $$;

create or replace function public.goats_code(p_serial text,p_rotate boolean) returns text
language plpgsql security definer set search_path='' as $$
declare c text;
begin
 if not public.goats_admin() then raise exception 'Accesso riservato'; end if;
 if p_rotate then
  -- Bloccare prima il codice, nello stesso ordine della registrazione.
  perform 1 from goats_private.codes where serial=p_serial for update;
  if not found or not exists(select from public.goats_rlcd where serial=p_serial and owner_id is null)
  then raise exception 'Dispositivo già registrato o codice assente'; end if;
  c:=goats_private.save_code(p_serial);
  insert into public.goats_events(serial,event) values(p_serial,'Rigenerazione codice');
 else
  select v.decrypted_secret into c from goats_private.archive a
  join vault.decrypted_secrets v on v.id=a.secret_id where a.serial=p_serial;
 end if;
 return c;
end $$;

create or replace function public.goats_category(p_serial text,p_category text) returns boolean
language plpgsql security definer set search_path='' as $$
begin
 if not public.goats_admin() or p_category is null then raise exception 'Accesso riservato'; end if;
 update public.goats_rlcd set category=p_category where serial=p_serial and category is distinct from p_category;
 if found then insert into public.goats_events(serial,event) values(p_serial,'Categoria '||p_category); end if;
 return found;
end $$;
revoke all on function public.goats_code(text,boolean),public.goats_category(text,text),public.goats_issue(text) from public,anon,authenticated;
grant execute on function public.goats_code(text,boolean),public.goats_category(text,text),public.goats_issue(text) to authenticated;
notify pgrst,'reload schema';
commit;
select 'GOATS 1.3 pronto' as esito;
