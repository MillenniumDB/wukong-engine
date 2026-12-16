"""Render the textual guidance of an XSchema knowledge model for the E1 baselines.

E1 (rebuttal): give Neo4j GraphRAG and LlamaIndex the same extraction information
Wukong gets, as text, without changing their pipelines. This module is the single
source of that text, so both tools receive identical wording.

What is rendered (all of it comes from knowledge_model.json; nothing else is added):
  * extraction_config.llm.domain                       -> domain sentence
  * entity/relationship description, instructions      -> type guidance
  * field description, instructions, examples,
    options, regex, required                           -> field guidance (scoped to its type)
  * document_collections + instructions.{document,chunk}
    + fields.*.retrieval_mode                          -> per-article applicability
  * relationship endpoints' context levels             -> per-article relation scope

The per-article part needs the article's collection (player/team/city/owner
article). The user decided (2026-12-15) that the baselines are told the article
type, so this is an information-matched comparison that also carries the binding
information as text. It is text only: nothing here is enforced. Not rendered
(execution, no textual counterpart): deduplication, merge strategies,
default_merge_strategy, primary_key semantics beyond what the tools already have.
"""

from __future__ import annotations

ARTICLE_COLLECTION = {'player': 'players', 'team': 'teams', 'city': 'cities', 'owner': 'owners'}
NOT_RENDERED = ('deduplication', 'default_merge_strategy', 'merge_strategy', 'primary_key', 'data_type')


def _a(word: str) -> str:
    return ('an ' if word[:1].lower() in 'aeiou' else 'a ') + word


def _sentence(s: str) -> str:
    s = s.strip()
    return s if not s or s[-1] in '.!?' else s + '.'


def field_text(fd: dict) -> str:
    """All textual guidance of one field, in a fixed order."""
    parts = [_sentence(fd.get('description', ''))]
    if fd.get('instructions'):
        parts.append(_sentence(fd['instructions']))
    if fd.get('examples'):
        parts.append('Examples: ' + '; '.join(f'"{e}"' for e in fd['examples']) + '.')
    if fd.get('options'):
        parts.append('Allowed values: ' + ', '.join(f'"{o}"' for o in fd['options']) + ' (use exactly one of these).')
    if fd.get('regex'):
        parts.append(f'The value must match the regular expression {fd["regex"]}.')
    if fd.get('required'):
        parts.append('Required.')
    return ' '.join(p for p in parts if p)


def relation_type_text(rt: dict) -> str:
    return ' '.join(p for p in (_sentence(rt.get('description', '')), _sentence(rt.get('instructions', ''))) if p)


def _role(et: dict, coll: str) -> str | None:
    dc = et.get('document_collections', {})
    if dc.get('document') == coll:
        return 'document'
    if coll in (dc.get('chunk') or []):
        return 'chunk'
    return None


def _fields_for(et: dict, level: str) -> list[str]:
    return [f for f, fd in et['fields'].items()
            if (fd.get('retrieval_mode') or {}).get(level, 'extract') != 'skip']


def article_block(km: dict, article: str, *, ent_label, rel_label, prop_name, with_field_guidance: bool) -> str:
    """Guidance block for one passage of an article of type `article` (player/team/city/owner).

    ent_label(type) / rel_label(type) / prop_name(type, field) give the tool's own names.
    with_field_guidance: repeat field guidance here (for tools whose schema slots cannot
    scope it to a type, i.e. LlamaIndex); otherwise list only the field names.
    """
    coll = ARTICLE_COLLECTION[article]
    ents, rels = km['entity_types'], km['relationship_types']
    subj = next(t for t, et in ents.items() if (et.get('document_collections') or {}).get('document') == coll)
    out = []
    domain = (km.get('extraction_config', {}).get('llm') or {}).get('domain')
    if domain:
        out.append(f'Domain: {_sentence(domain)}')
    out.append(f'The text below is a passage from an article about {_a(ent_label(subj))} '
               f'({_a(article)} article). Extraction guidance for this passage:')
    out.append('')
    out.append('Node types:')
    for t, et in ents.items():
        role = _role(et, coll)
        head = f'- {ent_label(t)}: {_sentence(et.get("description", ""))}'
        if role is None:
            out.append(f'{head} Do not extract {ent_label(t)} nodes from this article.')
            continue
        instr = (et.get('instructions') or {}).get(role, '')
        out.append(f'{head} {_sentence(instr)}'.rstrip())
        fields = _fields_for(et, role)
        if role == 'chunk':
            note = (f'  For {ent_label(t)} nodes extracted from this passage, fill only: '
                    + ', '.join(prop_name(t, f) for f in fields) + '.')
        else:
            others = [prop_name(t, f) for f in et['fields'] if f not in fields]
            note = (f'  For the article\'s subject, fill: ' + ', '.join(prop_name(t, f) for f in fields) + '.'
                    + (f' Do not fill {", ".join(others)}.' if others else ''))
            note += f' Other {ent_label(t)} nodes are not extracted from this article.'
        out.append(note)
        if with_field_guidance:
            for f in fields:
                out.append(f'  - {prop_name(t, f)}: {field_text(et["fields"][f])}')
    out.append('')
    out.append('Relationship types:')
    for r, rt in rels.items():
        scopes = []
        for s, tgts in rt['endpoints'].items():
            for o, ctxs in tgts.items():
                for c in ctxs:
                    sl, tl = c['source_context_levels'], c['target_context_levels']
                    if _role(ents[s], coll) != sl or _role(ents[o], coll) != tl:
                        continue
                    sdesc = f"the article's subject {ent_label(s)}" if sl == 'document' else f'{_a(ent_label(s))} named in the passage'
                    odesc = f"the article's subject {ent_label(o)}" if tl == 'document' else f'{_a(ent_label(o))} named in the passage'
                    scopes.append(f'from {sdesc} to {odesc}')
        head = f'- {rel_label(r)}: {relation_type_text(rt)}'
        if not scopes:
            out.append(f'{head} Do not extract {rel_label(r)} relationships from this article.')
            continue
        out.append(f'{head} In this article, extract it only ' + '; or '.join(scopes) + '.')
        if with_field_guidance:
            for f, fd in (rt.get('fields') or {}).items():
                out.append(f'  - {f}: {field_text(fd)}')
    return '\n'.join(out)
