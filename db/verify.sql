-- SK ATELIER — contrôle de la base, en lecture seule.
-- À coller dans Supabase → SQL Editor → New query → Run.
-- Ne modifie rien. Rend un tableau de lignes « quoi / état ».
--
-- À faire une fois après le schéma, et une fois après la migration.

select 'table ' || c.relname as controle,
       case when c.relrowsecurity then 'RLS allumée' else 'RLS ÉTEINTE — à corriger' end as etat
  from pg_class c
 where c.oid in ('public.site'::regclass, 'public.projects'::regclass,
                 'public.project_texts'::regclass, 'public.revisions'::regclass)

union all
select 'politique ' || p.tablename || '.' || p.policyname,
       p.cmd || ' pour ' || array_to_string(p.roles, ' + ')
  from pg_policies p
 where p.schemaname = 'public'

union all
select 'lignes ' || x.t, x.n::text
  from (select 'site' as t, count(*) as n from public.site
        union all select 'projects', count(*) from public.projects
        union all select 'project_texts', count(*) from public.project_texts
        union all select 'revisions', count(*) from public.revisions
        union all select 'editors', count(*) from public.editors) x

union all
select 'bucket photos',
       case when b.public then 'PUBLIC — à rendre privé' else 'privé' end
  from storage.buckets b
 where b.id = 'photos'

union all
select 'accès anon',
       coalesce(string_agg(distinct g.table_name || ':' || g.privilege_type, ', '), 'aucun privilège')
  from information_schema.role_table_grants g
 where g.grantee = 'anon' and g.table_schema = 'public'

order by controle;
