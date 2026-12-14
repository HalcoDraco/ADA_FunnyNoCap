# Wikipedia top-60 articles without a topic: one written rule (wiki_rule)

13 Dec 2026. This applies one rule to **every** W1/W2 epoch top-60 row that `wikipedia_epoch_hits.csv`
does not assign to a topic: 630 of 840 rows (346 articles). Outputs:

- `reports/ch3_extension/topics/wikipedia_skip_table.csv`: one row per unmapped row (source, epoch, rank,
  article, class, topic, n_all, n_contests_all, note). `class` is one of the five skip classes, `new_topic`
  (the candidate passed support) or `low_support`.
- `data/lexicon/world_topics_ext_wiki_rule_additions.json`: the 22 kept topics only. Same format as
  `world_topics_ext_wiki_additions.json`, with `source: "wiki_rule"`. **Not merged**: nothing in
  `ch3x_freeze.py`, the hand map or the lexicons was edited.

## The rule

> wiki_rule (13 Dec 2026). Scope: every row of the epoch top-60 lists (W1 news: epoch_top_news.csv, rank <= 60; W2 trends: epoch_top_trends.csv, trend_rank 1-60) whose article is not in wikipedia_epoch_hits.csv. Each article gets exactly one class, decided in this order.
> 1. Skip classes (no topic), checked first on the article's type:
>  - place_or_institution: countries, cities, regions, peoples, governments, offices, legislatures, political parties, armed forces, public broadcasters, international organisations, currencies (United_States, Kabul, President_of_Russia, United_States_Senate, Israel_Defense_Forces, United_States_dollar). A place stays here even when an existing topic's patterns name it (Ukraine, Israel, West_Bank).
>  - generic_concept: generic pages (Airstrike, Flood, Civilian, Explosion, Missile, Ceasefire, Sentence_(law), Media, Sex, Earth, Periodic_table, Index_(statistics), Null).
>  - evergreen_historical: people and events whose prominence is not tied to 2016-2024 news: dead before 2016, or famous for acts that ended before 2016 and listed because of a retrospective (biopic, documentary, drama) (Hitler, World War II, Elvis Presley, Jeffrey Dahmer, Michael Jordan, O. J. Simpson). A person who died in 2016-2024 is not evergreen if the death falls in (or within 2 months before) an epoch where the article is listed.
>  - site_or_bot: websites, apps, software, error pages, adult pages and bot-like pages (Wikipedia, Google, WhatsApp, Microsoft_Office, HTTP_404, Pornhub, XXX, AMGTV, Skathi_(moon)).
>  - already_covered: a specific subject (rule 2 type) that an existing topic of world_topics_ext_v1.json is about (screen: the existing include patterns match the article name; then check it is the same subject, not a pattern collision such as 'world cup' in Cricket_World_Cup or a deliberate exclude such as 'bill clinton' in clinton_2016). These go to the hand map, not to a new topic.
> 2. Every other article (a specific person, event, organisation, conflict, sports event or league, film, TV series, band or other work) becomes a candidate topic. Several articles of one subject form one topic: the parts of one conflict (Taliban + War_in_Afghanistan), the people of one trial (Johnny_Depp + Amber_Heard), the films of one franchise (as star_wars does: Marvel films, DC films). key = snake_case name; source = wiki_rule; wiki = the article(s).
>  - include = the full name plus distinctive name forms that unambiguously mean the subject in English: surname alone only if unambiguous (yes: depp, kanye, messi, dicaprio, bowie; no: prince, jordan, curry, james, ronaldo, kobe, tate, truss, gosling); nicknames and birth names (cassius clay, the governator, aoc). A conflict: its name forms and its named belligerent organisations, not the country or city names. A work: its title (or the distinctive part of it) and the names of title characters (batman, superman, spider-man, godzilla, pennywise for It); if the title is a common word or phrase (It, Us, Joker, Dune, Tenet, Leo, The Boys), only title + (movie|film|series|show). No ambiguous/context patterns. exclude only for obvious collisions (penny-wise and pound-foolish, Black Panther Party, Indian Premier League in premier_league).
>  - kind: news_event for conflicts, crises, protests, trials, deaths, elections, disasters and tournaments; a person is a news_event when Wikipedia dates a death, arrest or trial of that person in (or within 2 months before) an epoch where the article is listed. active = the event dates from Wikipedia, start to end + 2 months, with active_basis. persistent_politics: living political figures and standing political subjects, active 2016-01-01..2024-12-31. control: entertainment works, celebrities, athletes, sports leagues/clubs and brands without such a dated event, active 2016-01-01..2024-12-31.
> 3. Patterns are written from the subject only. No votes, ratings, scores, finalists or other outcome column are read. Matches are counted with ch3x_topics.load_captions / tag_dated / candidate_counts. Patterns were changed after counting only to remove an obvious collision seen in the matched strings, never to reach the threshold.
> 4. Support (pre-registered): a candidate is kept only with >= 30 matching captions (n_all) in >= 3 contests (n_contests_all) over the whole archive. Otherwise it is skipped as low_support with its counts.

## Counts per class

| class | rows | articles |
|---|---|---|
| place_or_institution | 241 | 69 |
| generic_concept | 24 | 20 |
| evergreen_historical | 60 | 32 |
| site_or_bot | 34 | 18 |
| already_covered (hand-map additions below) | 47 | 30 |
| candidate, kept (`new_topic`) | 65 | 47 (22 topics) |
| candidate, `low_support` | 159 | 130 (118 topics) |
| **total** | **630** | **346** |

140 candidate topics were written once and counted once (see "Pattern changes after counting").

- place_or_institution: Afghanistan, Argentina, Australia, BBC_World_Service, Baghdad, Belarus, Belgium, Brazil, California, Canada, China, Democratic_Party_(United_States), Democratic_Republic_of_the_Congo, Donetsk_Oblast, Egypt, European_Union, France, Germany, Hong_Kong, Idlib_Governorate, India, Indonesia, Iran, Iraq, Israel, Israel_Defense_Forces, Italy, Japan, Kabul, Lebanon, Libya, London, Malaysia, Mexico, Michigan, Myanmar, New_Zealand, Nigeria, Pakistan, Palestinians, Philippines, Poland, President_of_Russia, President_of_Venezuela, Republican_Party_(United_States), Russia, Russian_Armed_Forces, Russian_Ground_Forces, Saudi_Arabia, South_Africa, South_Korea, Spain, Sudan, Syrian_Arab_Army, Taiwan, Thailand, Turkey, Ukraine, United_Kingdom, United_Nations, United_Nations_Security_Council, United_States, United_States_Armed_Forces, United_States_House_of_Representatives, United_States_Senate, United_States_dollar, Venezuela, West_Bank, Yemen.
- generic_concept: Airstrike, Car_bomb, Ceasefire, Civilian, Drone_warfare, Earth, Emergency_evacuation, Explosion, Flood, Index_(statistics), Media, Militant, Missile, Null, Periodic_table, Sentence_(law), Sex, Shell_(projectile), Shootout, Suicide_attack.
- evergreen_historical: Adolf_Hitler, Albert_Einstein, Alexander_Hamilton, Charles_Manson, Christopher_Scarver, Cleopatra, David_Beckham, Diana,_Princess_of_Wales, Edward_VIII, Elvis_Presley, Freddie_Mercury, George_VI, Jeffrey_Dahmer, Jimmy_Hoffa, John_Wayne_Gacy, Margaret_Thatcher, Marilyn_Monroe, Michael_Jackson, Michael_Jordan, Napoleon, O._J._Simpson, Pablo_Escobar, Princess_Margaret,_Countess_of_Snowdon, Queen_(band), Queen_Victoria, Ronald_Reagan, Steve_Jobs, Ted_Bundy, Tupac_Shakur, Winston_Churchill, World_War_I, World_War_II.
- site_or_bot: AMGTV, F5_Networks, Flipkart, Google, Google_Translate, Google_logo, HTTP_404, Kayden_Boche, Microsoft_Office, Pornhub, Skathi_(moon), WhatsApp, Wikipedia, XNXX, XVideos, XXX, XXXX, XXX_(franchise).

Judgement calls inside the classes (also in the `note` column of the table):
- **Kabul** is classified as a city (rule 1). The brief's rule-2 example groups Kabul with Taliban. If the lead
  prefers the example, add `Kabul,afghanistan_war` to the map. "kabul" is not a pattern; only "fall of kabul" is.
- Countries that existing topics already name in their patterns stay place_or_institution: Ukraine
  (`ukrain\w*` in ukraine_war), Israel, Palestinians, West_Bank, Israel_Defense_Forces (`israel\w*`,
  `palestin\w*`, `west bank` in israel_gaza) and Syrian_Arab_Army (`syria\w*` in isis_syria). If you add them
  to the map instead, the reason is a pattern match, not the rule.
- evergreen judgement calls by the retrospective clause: Michael_Jordan (The Last Dance 2020, Air 2023),
  David_Beckham (Netflix 2023), O._J._Simpson (listed 2016 for the FX series; his death in Apr 2024 falls in an
  epoch where he is not listed), Charles_Manson (died Nov 2017 in P1, listed in P2), and Queen_(band)
  (Bohemian Rhapsody, like Freddie Mercury).
- XXX_(franchise) is site_or_bot: the title "XXX" is listed next to XXX and XXXX, 91% mobile, and its peak
  week (Mar 2018) is not the film's release (Jan 2017). The mechanical alternative (a film candidate with
  only "xander cage") would have zero support anyway.
- Bill_Clinton is **not** already_covered: clinton_2016 excludes "bill clinton" on purpose. He became a
  candidate and has low support (15 captions).
- Cricket_World_Cup, 2023_Cricket_World_Cup and ICC_Men's_T20_World_Cup are matched by world_cup's
  "world cup", but they are not the same subject. They became candidate cricket_world_cup, which has 0
  captions. world_cup has no cricket exclude, which is harmless at 0 captions.

## Kept topics (>= 30 captions in >= 3 contests)

n_in_window = captions whose contest deadline falls in `active` (candidate_counts).

| topic | kind | wiki | n_all | n_contests_all | n_in_window |
|---|---|---|---|---|---|
| afghanistan_war | news_event | Taliban, War_in_Afghanistan_(2001–2021), Afghan_conflict | 30 | 13 | 27 |
| depp_heard | news_event | Johnny_Depp, Amber_Heard | 107 | 21 | 8 |
| david_bowie | news_event | David_Bowie | 45 | 28 | 0 |
| muhammad_ali | news_event | Muhammad_Ali | 59 | 3 | 0 |
| alexandria_ocasio_cortez | persistent_politics | Alexandria_Ocasio-Cortez | 31 | 26 | 31 |
| elton_john | control | Elton_John | 261 | 36 | 261 |
| kanye_west | control | Kanye_West | 88 | 53 | 88 |
| kim_kardashian | control | Kim_Kardashian | 39 | 25 | 39 |
| lady_gaga | control | Lady_Gaga | 78 | 39 | 78 |
| leonardo_dicaprio | control | Leonardo_DiCaprio | 31 | 21 | 31 |
| lionel_messi | control | Lionel_Messi | 43 | 4 | 43 |
| tom_brady | control | Tom_Brady | 43 | 24 | 43 |
| tom_cruise | control | Tom_Cruise | 50 | 25 | 50 |
| queens_gambit | control | The_Queen's_Gambit_(miniseries) | 43 | 8 | 43 |
| walking_dead | control | The_Walking_Dead_(TV_series) | 30 | 12 | 30 |
| westworld | control | Westworld_(TV_series) | 50 | 20 | 50 |
| handmaids_tale | control | The_Handmaid's_Tale_(TV_series) | 52 | 5 | 52 |
| godzilla_vs_kong | control | Godzilla_vs._Kong | 563 | 69 | 563 |
| it_2017 | control | It_(2017_film) | 54 | 7 | 54 |
| marvel_mcu | control | 16 MCU articles (Avengers, Black Panther, Spider-Man, ... see JSON) | 173 | 75 | 173 |
| dc_films | control | Batman_v_Superman, Suicide_Squad, The_Suicide_Squad, Justice_League, Zack_Snyder's_Justice_League, Black_Adam | 384 | 102 | 384 |
| stranger_things | control | Stranger_Things (3 articles) | 124 | 27 | 124 |

Notes for the merge:
- **Only 4 of the 22 kept topics are dated news events.** david_bowie (died 10 Jan 2016) and muhammad_ali
  (died 3 Jun 2016) have **0 captions in their active window**: the archive's first deadline is 21 Feb 2016,
  and no contest closes between 3 Jun and 3 Aug 2016. depp_heard has 8 captions in 3 contests in its window.
  Most of its captions are pirate jokes ("Johnny Depp" as Jack Sparrow). afghanistan_war is just at the
  threshold (30 captions, 24 of them "taliban").
- Several topics rely heavily on one contest (share of matches in the top contest): lionel_messi 0.93 (puns on
  "messy"), handmaids_tale 0.90, queens_gambit 0.81, muhammad_ali 0.71, stranger_things 0.63. They pass the
  pre-registered rule but are thin.
- godzilla_vs_kong ("godzilla" 370, "king kong" 193), dc_films ("batman" 260, "superman" 119) and marvel_mcu
  ("spider-man" spellings 76) are carried by the title characters. The rule allows title characters, so
  these topics measure the characters rather than the specific films. That is acceptable for control topics.
- Near-misses below the threshold: lebron_james 27/20, dwayne_johnson 26/9, critical_race_theory 25/18,
  pete_buttigieg 22/12, stephen_hawking 21/13.

### Pattern changes after counting

I checked the matched strings of the kept topics for collisions (caption text only, no outcomes). Two
patterns changed:
- it_2017: "pennywise" also matched the idiom "penny-wise, pound-foolish". I added
  `exclude: pennywise,? (?:and |but |not |or )?(?:\w+ )?foolish`. n_all went from 57 to 54.
- marvel_mcu: "avengers?" became "avengers", because the singular "avenger" is a generic word. n_all went
  from 181 to 173.

Before writing the rule I had also removed two non-title-character names ("thanos" in marvel_mcu,
"homelander" in the_boys) without counting them. No pattern was changed to reach the threshold.

## Low support (118 topics; captions / contests)

| topic | articles | n_all | n_contests_all |
|---|---|---|---|
| lebron_james | LeBron_James | 27 | 20 |
| dwayne_johnson | Dwayne_Johnson | 26 | 9 |
| critical_race_theory | Critical_race_theory | 25 | 18 |
| pete_buttigieg | Pete_Buttigieg | 22 | 12 |
| stephen_hawking | Stephen_Hawking | 21 | 13 |
| betty_white | Betty_White | 16 | 11 |
| sean_connery | Sean_Connery | 16 | 8 |
| bill_clinton | Bill_Clinton | 15 | 14 |
| top_gun_maverick | Top_Gun:_Maverick | 15 | 11 |
| clint_eastwood | Clint_Eastwood | 15 | 7 |
| cardi_b | Cardi_B | 14 | 12 |
| jennifer_lopez | Jennifer_Lopez | 13 | 12 |
| eminem | Eminem | 12 | 7 |
| harry_styles | Harry_Styles | 11 | 9 |
| keanu_reeves | Keanu_Reeves | 11 | 9 |
| pope_francis | Pope_Francis | 11 | 7 |
| ed_sheeran | Ed_Sheeran | 10 | 8 |
| arnold_schwarzenegger | Arnold_Schwarzenegger | 8 | 8 |
| riverdale | Riverdale_(2017_TV_series) | 7 | 7 |
| ryan_gosling | Ryan_Gosling | 7 | 6 |
| bradley_cooper | Bradley_Cooper | 7 | 3 |
| billie_eilish | Billie_Eilish | 6 | 6 |
| margot_robbie | Margot_Robbie | 6 | 6 |
| ariana_grande | Ariana_Grande | 6 | 5 |
| the_revenant | The_Revenant_(2015_film) | 6 | 3 |
| deadpool | Deadpool, Deadpool_(film) | 5 | 5 |
| jennifer_aniston | Jennifer_Aniston | 5 | 5 |
| scarlett_johansson | Scarlett_Johansson | 5 | 5 |
| the_last_of_us | The_Last_of_Us_(TV_series) | 5 | 5 |
| x_men | X-Men:_Apocalypse | 5 | 5 |
| ryan_reynolds | Ryan_Reynolds | 4 | 4 |
| schitts_creek | Schitt's_Creek | 4 | 4 |
| stephen_curry | Stephen_Curry | 4 | 4 |
| timothee_chalamet | Timothée_Chalamet | 4 | 4 |
| the_witcher | The_Witcher_(TV_series) | 4 | 3 |
| zendaya | Zendaya | 4 | 3 |
| no_time_to_die | No_Time_to_Die | 4 | 1 |
| gal_gadot | Gal_Gadot | 3 | 3 |
| jason_momoa | Jason_Momoa | 3 | 3 |
| nipsey_hussle | Nipsey_Hussle | 3 | 3 |
| liz_truss | Liz_Truss | 3 | 2 |
| animal_2023 | Animal_(2023_film) | 2 | 2 |
| hamilton_musical | Hamilton_(musical) | 2 | 2 |
| matthew_perry | Matthew_Perry | 2 | 2 |
| rfk_jr | Robert_F._Kennedy_Jr. | 2 | 2 |
| alan_rickman | Alan_Rickman | 1 | 1 |
| andrew_tate | Andrew_Tate | 1 | 1 |
| anna_sorokin | Anna_Sorokin | 1 | 1 |
| anya_taylor_joy | Anya_Taylor-Joy | 1 | 1 |
| carrie_fisher | Carrie_Fisher | 1 | 1 |
| cillian_murphy | Cillian_Murphy | 1 | 1 |
| donald_glover | Donald_Glover | 1 | 1 |
| european_migrant_crisis | 2015_European_migrant_crisis | 1 | 1 |
| hong_kong_protests | 2019–2020_Hong_Kong_protests | 1 | 1 |
| joaquin_phoenix | Joaquin_Phoenix | 1 | 1 |
| joker_2019 | Joker_(2019_film) | 1 | 1 |
| killers_of_the_flower_moon | Killers_of_the_Flower_Moon_(film) | 1 | 1 |
| kobe_bryant | Kobe_Bryant | 1 | 1 |
| kylian_mbappe | Kylian_Mbappé | 1 | 1 |
| manchester_united | Manchester_United_F.C. | 1 | 1 |
| millie_bobby_brown | Millie_Bobby_Brown | 1 | 1 |
| money_heist | Money_Heist | 1 | 1 |
| rishi_sunak | Rishi_Sunak | 1 | 1 |
| venezuela_crisis | Juan_Guaidó, Nicolás_Maduro, Venezuelan_presidential_crisis | 1 | 1 |
| al_shabaab_somalia | Al-Shabaab_(militant_group), Somali_Civil_War_(2009–present) | 0 | 0 |
| anne_heche | Anne_Heche | 0 | 0 |
| avatar_way_of_water | Avatar:_The_Way_of_Water | 0 | 0 |
| brahmastra | Brahmāstra:_Part_One_–_Shiva | 0 | 0 |
| bts | BTS_(band) | 0 | 0 |
| cameron_boyce | Cameron_Boyce | 0 | 0 |
| catalonia_crisis | 2017–2018_Spanish_constitutional_crisis | 0 | 0 |
| chadwick_boseman | Chadwick_Boseman | 0 | 0 |
| champions_league | UEFA_Champions_League | 0 | 0 |
| conor_mcgregor | Conor_McGregor | 0 | 0 |
| cricket_world_cup | 2023_Cricket_World_Cup, Cricket_World_Cup, ICC_Men's_T20_World_Cup | 0 | 0 |
| cristiano_ronaldo | Cristiano_Ronaldo | 0 | 0 |
| dune_2021 | Dune_(2021_film) | 0 | 0 |
| duterte | Philippine_drug_war, Rodrigo_Duterte | 0 | 0 |
| exo_band | Exo_(band) | 0 | 0 |
| indian_election_2024 | 2024_Indian_general_election | 0 | 0 |
| indian_premier_league | Indian_Premier_League | 0 | 0 |
| iraqi_protests | 2019–2021_Iraqi_protests | 0 | 0 |
| jawan | Jawan_(film) | 0 | 0 |
| jenna_ortega | Jenna_Ortega | 0 | 0 |
| kgf | K.G.F:_Chapter_2 | 0 | 0 |
| leo_2023 | Leo_(2023_Indian_film) | 0 | 0 |
| libyan_civil_war | Libyan_civil_war_(2014–2020) | 0 | 0 |
| lisa_marie_presley | Lisa_Marie_Presley | 0 | 0 |
| luke_perry | Luke_Perry | 0 | 0 |
| mahsa_amini_protests | Mahsa_Amini_protests | 0 | 0 |
| moro_conflict | Moro_conflict | 0 | 0 |
| naya_rivera | Naya_Rivera | 0 | 0 |
| once_upon_a_time_in_hollywood | Once_Upon_a_Time_in_Hollywood | 0 | 0 |
| parasite_2019 | Parasite_(2019_film) | 0 | 0 |
| pathaan | Pathaan_(film) | 0 | 0 |
| ponniyin_selvan | Ponniyin_Selvan:_I | 0 | 0 |
| premier_league | Premier_League | 0 | 0 |
| prince_musician | Prince_(musician) | 0 | 0 |
| rami_malek | Rami_Malek | 0 | 0 |
| rings_of_power | The_Lord_of_the_Rings:_The_Rings_of_Power | 0 | 0 |
| rrr | RRR_(film) | 0 | 0 |
| saltburn | Saltburn_(film) | 0 | 0 |
| sudan_war | Rapid_Support_Forces, Sudanese_civil_war_(2023–present) | 0 | 0 |
| sunny_leone | Sunny_Leone | 0 | 0 |
| sushant_singh_rajput | Sushant_Singh_Rajput | 0 | 0 |
| tenet | Tenet_(film) | 0 | 0 |
| the_boys | The_Boys_(2019_TV_series), The_Boys_(TV_series) | 0 | 0 |
| the_idol | The_Idol_(TV_series) | 0 | 0 |
| thirteen_reasons_why | 13_Reasons_Why | 0 | 0 |
| tom_holland | Tom_Holland | 0 | 0 |
| typhoon_season_2016 | 2016_Pacific_typhoon_season | 0 | 0 |
| uefa_euro | UEFA_Euro_2016, UEFA_Euro_2020, UEFA_Euro_2024 | 0 | 0 |
| us_2019 | Us_(2019_film) | 0 | 0 |
| val_kilmer | Val_Kilmer | 0 | 0 |
| vikram_2022 | Vikram_(2022_film) | 0 | 0 |
| virat_kohli | Virat_Kohli | 0 | 0 |
| xxxtentacion | XXXTentacion | 0 | 0 |
| yemen_war_houthis | Houthis, Yemeni_civil_war_(2014–present) | 0 | 0 |
Reviewer cases, now decided by the rule: Taliban/Afghanistan → afghanistan_war (kept, Afghanistan and
Kabul are places); Depp–Heard → depp_heard (kept); Pope_Francis → low_support (11/7, "pope" alone is
ambiguous); Iran → place_or_institution; AOC → kept; Stranger Things → kept.

## Proposed hand-map additions (already_covered: article → topic)

These articles' subjects already belong to an existing ext_v1 topic. Adding them to
`data/lexicon/ext_wiki_topic_map.csv` would turn their rows into epoch hits.

| article | topic | listed in |
|---|---|---|
| War_in_Iraq_(2013–2017) | isis_syria | nP0 |
| Syrian_Observatory_for_Human_Rights | isis_syria | nP0 |
| Benjamin_Netanyahu | israel_gaza | nP2 |
| COVID-19_pandemic_in_the_United_States | covid | nP3, nP4, nP5 |
| COVID-19_pandemic_in_Europe | covid | nP3, nP4 |
| COVID-19_pandemic_in_Asia | covid | nP3, nP4 |
| COVID-19_pandemic_in_the_United_Kingdom | covid | nP3, nP4 |
| COVID-19_pandemic_in_North_America | covid | nP3, nP4 |
| COVID-19_pandemic_in_Canada | covid | nP3, nP4 |
| COVID-19_pandemic_in_France | covid | nP3, nP4 |
| COVID-19_pandemic_in_Spain | covid | nP3 |
| COVID-19_pandemic_in_India | covid | nP3, nP4 |
| COVID-19_pandemic_in_Italy | covid | nP3, nP4 |
| COVID-19_pandemic_in_Russia | covid | nP3, nP4 |
| COVID-19_pandemic_in_Indonesia | covid | nP3, nP4 |
| COVID-19_pandemic_in_Iran | covid | nP3 |
| COVID-19_pandemic_in_Australia | covid | nP3, nP4 |
| COVID-19_pandemic_in_Japan | covid | nP3, nP4 |
| COVID-19_pandemic_in_Germany | covid | nP3, nP4 |
| COVID-19_pandemic_in_South_Korea | covid | nP3, nP4 |
| COVID-19_pandemic_in_Michigan | covid | nP3 |
| COVID-19_pandemic_in_New_York_(state) | covid | nP3 |
| COVID-19_pandemic_in_Brazil | covid | nP3 |
| COVID-19_pandemic_in_Malaysia | covid | nP4 |
| COVID-19_pandemic_in_the_Philippines | covid | nP4 |
| COVID-19_pandemic_in_Thailand | covid | nP4 |
| Israeli–Palestinian_conflict | israel_gaza | nP5, nP6 |
| Hezbollah–Israel_conflict_(2023–present) | israel_gaza | nP6 |
| 2024_Iran–Israel_conflict | israel_gaza | nP6 |
| 2026_FIFA_World_Cup | world_cup | tP5 |
## The 17 existing hand additions under the rule

These are reported only; nothing was changed. "Same" means the rule gives the same class and kind.

| topic | rule result | difference |
|---|---|---|
| isis_syria | same (news_event; organisation + conflict) | Patterns outside the rule: `syria\w*`, `aleppo` (place names), `al-?qaeda` (another organisation), `jihad\w*` (generic). Active: the rule would use 23 Mar 2019 (fall of Baghuz) + 2 months = 2019-05-23 for ISIS, or through 2024 if the Syrian civil war (to 8 Dec 2024) counts; the hand version ends 2019-03-31 without the 2 months. |
| north_korea | **different** | North_Korea is place_or_institution. Kim_Jong_Un would be a persistent_politics topic with "kim jong[- ]?un" and "little rocket ?man"; "north korea", "pyongyang", "dprk", "kim jong il" and "rocket man" (an Elton John song) would not be patterns. |
| obama | same (persistent_politics) | "michelle obama" is another person, but `obama\w*` already matches it. |
| israel_gaza | same for Gaza_war (Gaza_Strip is a place) | `israel\w*`, `palestin\w*`, `west bank` are place/people names outside the rule; hamas and hezbollah are belligerents and allowed. Active: the 2018 window would be the Gaza border protests 30 Mar 2018 to 27 Dec 2019 + 2 months, i.e. 2018-03-30 to 2020-02-27 (hand version: to 2018-06-30). |
| zika | same (news_event) | Active end: the rule gives WHO emergency end 18 Nov 2016 + 2 months = 2017-01-18 (hand: 2016-11-30). |
| guns | **different** | Mass_shooting is generic_concept: no topic. |
| mpox | same (news_event) | Active end: 11 May 2023 + 2 months = 2023-07-11 (hand: 2023-05-11). |
| trade_war | same (news_event) | "tariffs?" is generic, not a name form of the trade war. Active: Jan 2018 (first tariffs, 22 Jan) to the phase-one deal (15 Jan 2020) + 2 months = 2020-03-15 (hand: 2018-03-01 to 2020-01-31). |
| epstein | same (news_event, by the person rule: arrest and death in the listed P2) | Active: 2019-07-06 to 2019-10-10 (death 10 Aug + 2 months; hand: 2019-10-31). The hand version's 2024 window (court documents) would not be produced: those documents are not a death, arrest or trial of Epstein, and the article is not listed in P6. |
| qanon | same (persistent_politics) | "deep state" is a generic political phrase, not a name form of QAnon. The active window starts 2016-11-01 instead of 2016-01-01, which makes no difference in practice. |
| supreme_court | **different** | Supreme_Court_of_the_United_States is place_or_institution. Ruth_Bader_Ginsburg would be a news_event (death 18 Sep 2020 in the listed P3; active to 2020-11-18) and Amy_Coney_Barrett a persistent_politics topic. "supreme court", "scotus" and "justice X" would not be patterns. |
| chernobyl | **different** | Chernobyl_disaster (1986), listed in 2019 because of the HBO series, is evergreen_historical: no topic. |
| world_cup | same (news_event) | Active: start to end + 2 months, i.e. 2018-06-14 to 2018-09-15 and 2022-11-20 to 2023-02-18 (hand: about a month before to about 2 weeks after). "world cup" also matches cricket world cups (0 captions). |
| squid_game | **different kind** | A TV series is control (whole archive), not news_event. |
| millennials | **different** | Millennials (a generational cohort) is generic_concept: no topic. Its patterns (gen z, gen x, ok boomer, avocado toast) are other subjects. |
| facebook | **different** | A website/app, like WhatsApp and Google: site_or_bot, no topic. |
| star_wars | same (control) | The rule would use titles and title-character names ("star wars", "jedi", "skywalker", "rogue one", "mandalorian", "force awakens"). "darth \w+", "vader", "yoda", "lightsabers?", "wookiee?s?", "death star" and "the force be with" are not titles. |

**Summary:** under the rule, 7 of the 17 would differ in class or kind. 6 would get no topic or would be
split: north_korea (only Kim Jong Un would remain), guns, supreme_court (split into Ginsburg and Barrett),
chernobyl, millennials and facebook. squid_game would become a control. The other 10 have the same class,
with narrower patterns or slightly different active dates.

## Reproduction

The classification lists, the 140 candidate specs and the build were one-off scripts in a scratch directory.
They are not in the repo, because only these three files were to be created. Captions come from
`ch3x_topics.load_captions()` (2,255,721 captions, 378 contests, 21 Feb 2016 to 5 May 2024). Counts come
from `ch3x_topics.tag_dated` + `candidate_counts`, with each topic's `active` window as in the JSON
(the whole archive for low_support topics). No outcome column was read.
