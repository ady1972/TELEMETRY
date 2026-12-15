-- Dopo GOATS 1.3, eseguire nel SQL Editor del progetto.
begin;
alter table public.goats_rlcd add column if not exists firmware_enabled boolean not null default true;
alter table public.goats_rlcd add column if not exists model text not null default 'R42' check(model in ('R42','G43','T42'));
create sequence if not exists goats_private.g43 maxvalue 999999;
create sequence if not exists goats_private.t42 maxvalue 999999;
create table if not exists goats_private.delivery (
 serial text primary key references public.goats_rlcd,
 email text, last_request timestamptz, request_id uuid
);
revoke all on goats_private.delivery from public,anon,authenticated;

create or replace function public.goats_fw_allowed(p_mac text) returns boolean
language sql stable security definer set search_path='' as $$
 select coalesce((select firmware_enabled from public.goats_rlcd where mac=upper(p_mac)),true)
$$;

create or replace function public.goats_settings(p_serial text,p_enabled boolean,p_email text) returns void
language plpgsql security definer set search_path='' as $$
declare previous boolean; address text:=nullif(trim(p_email),''); old_address text;
begin
 if not public.goats_admin() then raise exception 'Accesso riservato'; end if;
 if length(address)>254 or address !~ '^[^@[:space:][:cntrl:]]+@[^@[:space:][:cntrl:]]+[.][^@[:space:][:cntrl:]]+$'
 then raise exception 'Email non valida'; end if;
 select firmware_enabled into strict previous from public.goats_rlcd where serial=p_serial for update;
 select email into old_address from goats_private.delivery where serial=p_serial;
 if previous is distinct from p_enabled then
  update public.goats_rlcd set firmware_enabled=p_enabled where serial=p_serial;
  insert into public.goats_events(serial,event) values(p_serial,case when p_enabled then 'Aggiornamenti abilitati' else 'Aggiornamenti disabilitati' end);
 end if;
 if address is distinct from old_address then
  insert into goats_private.delivery(serial,email) values(p_serial,address)
  on conflict(serial) do update set email=excluded.email;
  insert into public.goats_events(serial,event) values(p_serial,'Contatto di consegna aggiornato');
 end if;
end $$;

create or replace function public.goats_issue_config(p_mac text,p_enabled boolean,p_email text,p_model text) returns jsonb
language plpgsql security definer set search_path='' as $$
declare r jsonb; s text;
begin
 if not public.goats_admin() then raise exception 'Accesso riservato'; end if;
 if p_model='R42' then
  r:=public.goats_issue(p_mac);
 elsif p_model in ('G43','T42') then
  s:='GOATS-'||p_model||'-'||lpad((case when p_model='G43' then nextval('goats_private.g43') else nextval('goats_private.t42') end)::text,6,'0');
  insert into public.goats_rlcd(serial,model,mac,category) values(s,p_model,upper(translate(trim(p_mac),':-','')),'DEV');
  r:=jsonb_build_object('serial',s,'code',goats_private.save_code(s));
  insert into public.goats_events(serial,event) values(s,'Emissione');
 else raise exception 'Modello non valido'; end if;
 perform public.goats_settings(r->>'serial',p_enabled,p_email);
 return r;
end $$;

create or replace function public.goats_contacts() returns jsonb
language plpgsql stable security definer set search_path='' as $$
begin
 if not public.goats_admin() then raise exception 'Accesso riservato'; end if;
 return coalesce((select jsonb_object_agg(serial,email) from goats_private.delivery where email is not null),'{}'::jsonb);
end $$;

create or replace function public.goats_prepare_mail(p_serial text,p_email text,p_test boolean) returns jsonb
language plpgsql security definer set search_path='' as $$
declare code text; rid uuid:=gen_random_uuid();
begin
 if not public.goats_admin() then raise exception 'Accesso riservato'; end if;
 if not p_test then
 perform 1 from goats_private.codes where serial=p_serial for update;
 if not found or not exists(select from public.goats_rlcd where serial=p_serial and owner_id is null)
 then raise exception 'Codice già usato o dispositivo assente'; end if;
 code:=public.goats_code(p_serial,false);
 if code is null then raise exception 'Codice non archiviato. Rigeneralo prima di inviarlo.'; end if;
 end if;
 update goats_private.delivery set last_request=now(),request_id=rid where serial=p_serial and email=p_email
 and (last_request is null or last_request<now()-interval '60 seconds');
 if not found then raise exception 'Salva prima il recapito o attendi 60 secondi'; end if;
 insert into public.goats_events(serial,event) values(p_serial,case when p_test then 'Email di prova richiesta' else 'Invio codice richiesto' end);
 return jsonb_build_object('email',p_email,'code',code,'request_id',rid);
end $$;

create or replace function public.goats_mail_result(p_serial text,p_id uuid,p_ok boolean) returns void
language plpgsql security definer set search_path='' as $$
begin
 if not public.goats_admin() then raise exception 'Accesso riservato'; end if;
 update goats_private.delivery set request_id=null where serial=p_serial and request_id=p_id;
 if found then
  insert into public.goats_events(serial,event) values(p_serial,case when p_ok then 'Email accettata dal servizio' else 'Invio email non confermato' end);
 end if;
end $$;
revoke all on function public.goats_fw_allowed(text),public.goats_settings(text,boolean,text),public.goats_issue_config(text,boolean,text,text),public.goats_contacts(),public.goats_prepare_mail(text,text,boolean),public.goats_mail_result(text,uuid,boolean) from public,anon,authenticated;
grant execute on function public.goats_fw_allowed(text) to anon,authenticated;
grant execute on function public.goats_settings(text,boolean,text),public.goats_issue_config(text,boolean,text,text),public.goats_contacts(),public.goats_prepare_mail(text,text,boolean),public.goats_mail_result(text,uuid,boolean) to authenticated;
notify pgrst,'reload schema';
commit;
select 'GOATS 1.6 pronto' as esito;
