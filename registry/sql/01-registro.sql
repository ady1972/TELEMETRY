begin;
create schema goats_private;
revoke all on schema goats_private from public, anon, authenticated;
create table goats_private.admins (
 id uuid primary key references auth.users(id) on delete cascade
);
create sequence goats_private.serials maxvalue 999999;
create table public.goats_rlcd (
 serial text primary key default ('GOATS-R42-' || lpad(nextval('goats_private.serials')::text,6,'0')),
 mac text unique not null check(mac ~ '^[0-9A-F]{12}$' and mac not in ('000000000000','FFFFFFFFFFFF')),
 owner_id uuid references auth.users(id),
 created_at timestamptz not null default now()
);
create table goats_private.codes (
 serial text primary key references public.goats_rlcd,
 digest bytea not null
);
create table public.goats_events (
 id bigint generated always as identity primary key,
 serial text not null references public.goats_rlcd,
 event text not null, recorded_at timestamptz not null default now()
);
alter table public.goats_rlcd enable row level security;
alter table public.goats_events enable row level security;
revoke all on public.goats_rlcd, public.goats_events from public, anon, authenticated;
grant select on public.goats_rlcd, public.goats_events to authenticated;
create function public.goats_admin() returns boolean language sql stable security definer
set search_path = '' as $$
 select exists(select from goats_private.admins where id=auth.uid())
$$;
create policy read_rlcd on public.goats_rlcd for select to authenticated
 using (owner_id=auth.uid() or public.goats_admin());
create policy read_events on public.goats_events for select to authenticated
 using (exists(select from public.goats_rlcd d where d.serial=goats_events.serial));
create function public.goats_issue(p_mac text) returns jsonb language plpgsql security definer
set search_path = '' as $$
declare s text; secret text;
begin
 if not public.goats_admin() then raise exception 'Accesso riservato'; end if;
 insert into public.goats_rlcd(mac) values(upper(translate(trim(p_mac),':-',''))) returning serial into s;
 secret := replace(gen_random_uuid()::text,'-','');
 insert into goats_private.codes values(s,sha256(convert_to(secret,'UTF8')));
 insert into public.goats_events(serial,event) values(s,'Emissione');
 return jsonb_build_object('serial',s,'code',secret);
end $$;
create function public.goats_claim(p_serial text,p_mac text,p_code text) returns void language plpgsql security definer
set search_path = '' as $$
begin
 if auth.uid() is null then raise exception 'Accesso richiesto'; end if;
 delete from goats_private.codes c where c.serial=p_serial
 and c.digest=sha256(convert_to(lower(trim(p_code)),'UTF8'));
 if not found then raise exception 'Attivazione non valida'; end if;
 update public.goats_rlcd set owner_id=auth.uid() where serial=p_serial
 and mac=upper(translate(trim(p_mac),':-','')) and owner_id is null;
 if not found then raise exception 'Attivazione non valida'; end if;
 insert into public.goats_events(serial,event) values(p_serial,'Registrazione');
end $$;
revoke all on function public.goats_admin(), public.goats_issue(text), public.goats_claim(text,text,text) from public,anon,authenticated;
grant execute on function public.goats_admin(), public.goats_issue(text), public.goats_claim(text,text,text) to authenticated;
commit;
