# Chapter 3 extension: instructions for the LLM validation labels

Used for the two blind LLM passes (A, B) and the adjudication pass over
`reports/ch3_extension/validation/items.csv` (`src/scripts/ch3x_validation.py`). The
labellers see only the caption, the month of the contest and this page: never the lexicon
patterns, the lexicon prediction, the stratum, votes or ratings.

## Task

For each caption, list every topic below that the caption **refers to**: it mentions the
person, event, thing or issue, by name or by an unmistakable allusion that a reader of the
time would recognise. Use the month only to resolve references that depend on time (e.g.
"the president" is Trump from 2017-01 to 2021-01 and Biden after; "the virus" in 2020 is
COVID). Label the reference even if the month is outside the "when it was news" column:
that column only describes the topic.

- Answer `none` if no topic applies.
- A word that merely coincides with a topic is not a reference: "a wall" in a garden is not
  `border_wall`; "trumped" or a trump card is not `trump`; a mask at a masquerade is not
  `covid`; "the queen" of a chess board or a beehive is not `british_royals`; a robot as a
  generic sci-fi machine is `ai_chatbots` only if the caption is about AI that talks or
  writes; "tweet" of a bird is not `musk_twitter` or `trump`.
- Several topics can apply (e.g. "Trump's wall" → `trump;border_wall`).
- A person listed among a topic's Wikipedia articles counts for that topic only when the
  caption is about the matter that makes the topic: Putin is `mueller_russia` (Russia and
  Trump, the 2016 interference) before 2022-02 and `ukraine_war` from 2022-02 on; Elon Musk is
  `musk_twitter` from 2022-04 on, before that only if Twitter is involved (SpaceX or Tesla
  alone → `space_billionaires` or none); Kamala Harris is `biden` from 2019-04 on.
- "Deep state" → `qanon`; add `trump` only if Trump is referred to. "Obamacare" → 
  `health_care_repeal;obama`.
- Controls are ordinary topics too: label them by the same rule (a Netflix show →
  `streaming`; Uber/Lyft → `rideshare`; Starbucks/latte orders → `coffee_chains`; vegan,
  gluten-free, kale, keto → `food_fads`; Instagram/TikTok/influencers/selfies for posting →
  `tiktok_social`; Tinder/swiping/online dating → `dating_apps`; Amazon/Prime/Alexa/Bezos →
  `amazon`).

Output per caption: `sample_id,label` with `label` = topic keys joined by `;` (alphabetical
order not required) or `none`.

## Topics

| key | kind | Wikipedia article(s) | when it was news |
|---|---|---|---|
| `shutdown` | news_event | 2018–2019 United States federal government shutdown, January 2018 United States federal government shutdown | US federal shutdowns of 20-22 Jan 2018 and 22 Dec 2018-25 Jan 2019, window to 2 months after the end |
| `border_wall` | news_event | Mexico–United States barrier | Trump's border-wall pledge (campaign 2015-16) to the end of his term (wall funding fights, 2019 national emergency) |
| `us_elections` | news_event | 2016 United States presidential election, 2018 United States elections, 2020 United States presidential election, 2022 United States elections, 2024 United States presidential election | US federal election seasons: 2016 (Iowa caucus 1 Feb to Electoral College 19 Dec), 2018 midterms (primaries season to the last recounts), 2020 (Iowa 3 Feb to inauguration 20 Jan 2021, incl. mail-in/fraud claims), 2022 midterms (to the Georgia runoff 6 Dec), 2024 (Iowa caucus 15 Jan on) |
| `kavanaugh` | news_event | Brett Kavanaugh | nominated 9 Jul 2018, Ford allegations Sep 2018, confirmed 6 Oct 2018; window one month after |
| `kondo` | news_event | Marie Kondo | Netflix 'Tidying Up with Marie Kondo' released 1 Jan 2019 (window 4 months) |
| `fyre` | news_event | Fyre Festival | festival collapse 27-28 Apr 2017; Hulu and Netflix documentaries 14 and 18 Jan 2019 |
| `polar_vortex` | news_event | Polar vortex | cold waves: Jan 2018 bomb cyclone, late Jan 2019 North American cold wave, Feb 2021 Texas freeze |
| `brexit` | news_event | Brexit | referendum called 20 Feb 2016, vote 23 Jun 2016, withdrawal 31 Jan 2020, transition end 31 Dec 2020 (+1 month) |
| `banksy` | news_event | Banksy | 'Girl with Balloon' shredded at Sotheby's 5 Oct 2018 (window 2 months) |
| `anti_vax` | persistent_issue | Vaccine hesitancy, Measles | persistent: counts as current over the whole archive (2016-2024) (measles outbreaks 2019; COVID vaccine refusal and mandates 2021-22) |
| `trump` | persistent_politics | Donald Trump | candidate from 16 Jun 2015, president 20 Jan 2017-20 Jan 2021, then ex-president and 2024 candidate |
| `mueller_russia` | persistent_politics | Robert Mueller | DNC email leak 22 Jul 2016, special counsel 17 May 2017 to report 22 Mar 2019 and testimony 24 Jul 2019 |
| `trump_taxes` | persistent_politics | Tax returns of Donald Trump | refusal to release returns (May 2016), NYT tax story 27 Sep 2020, release by House committee 30 Dec 2022 |
| `fake_news_media` | persistent_politics | Fake news | 'fake news' as a political label from the 2016 campaign on; 'alternative facts' 22 Jan 2017 |
| `climate` | persistent_issue | Global warming | persistent: counts as current over the whole archive (2016-2024) |
| `metoo` | persistent_issue | Me Too movement | Weinstein reporting 5 Oct 2017 and #MeToo from 15 Oct 2017 on |
| `game_of_thrones` | control | Game of Thrones | control topic (pop culture, evergreen): whole archive |
| `dating_apps` | control | Tinder (app) | control topic (brand): whole archive |
| `amazon` | control | Amazon (company) | control topic (brand): whole archive |
| `covid` | news_event | COVID-19 pandemic, COVID-19 lockdowns, Social distancing, Face masks during the COVID-19 pandemic | first US case 20 Jan 2020 (WHO pandemic 11 Mar 2020) to the end of the US public health emergency 11 May 2023 |
| `covid_vaccine` | news_event | COVID-19 vaccine, COVID-19 vaccination in the United States | Pfizer efficacy announcement 9 Nov 2020, US rollout 14 Dec 2020, boosters Sep 2021, to the end of the US public health emergency 11 May 2023 |
| `remote_work` | news_event | Zoom Video Communications, Remote work, Impact of the COVID-19 pandemic on education | US stay-at-home orders and school closures from mid-March 2020; remote/hybrid work stays a news topic after (return-to-office fights 2022-24) |
| `karen` | news_event | Karen (slang) | 'Karen' slang became a national story after the Central Park birdwatching incident (25 May 2020); window to end 2021 (fixed, no event end) |
| `biden` | persistent_politics | Joe Biden, Kamala Harris, Presidency of Joe Biden | campaign launch 25 Apr 2019, president 20 Jan 2021 to the end of the archive |
| `clinton_2016` | news_event | Hillary Clinton, Hillary Clinton email controversy | Clinton's 2016 campaign (primaries from Feb 2016), Comey letter 28 Oct, election 8 Nov, Electoral College 19 Dec 2016 |
| `sanders` | news_event | Bernie Sanders | 2016 primaries (to the DNC 25-28 Jul 2016), 2020 campaign (19 Feb 2019 to suspension 8 Apr 2020), inauguration mittens meme 20 Jan 2021 |
| `health_care_repeal` | news_event | Efforts to repeal the Affordable Care Act, American Health Care Act of 2017 | ACA repeal effort: Congress starts repeal 4 Jan 2017, AHCA 6 Mar-4 May 2017, Senate 'skinny repeal' fails 28 Jul, Graham-Cassidy dropped 26 Sep 2017 |
| `pruitt_epa` | news_event | Scott Pruitt | Scott Pruitt EPA administrator 17 Feb 2017 to resignation 5 Jul 2018 (+1 month); ethics scandals spring 2018 |
| `tax_reform_2017` | news_event | Tax Cuts and Jobs Act | GOP tax framework 27 Sep 2017, Tax Cuts and Jobs Act signed 22 Dec 2017 (+2 months) |
| `united_airlines` | news_event | United Express Flight 3411 incident | passenger dragged off United Express flight 3411 on 9 Apr 2017 (window 2 months) |
| `solar_eclipse` | news_event | Solar eclipse of August 21, 2017, Solar eclipse of October 14, 2023, Solar eclipse of April 8, 2024 | scheduled US eclipses (4 weeks before to 2 weeks after): total 21 Aug 2017, annular 14 Oct 2023, total 8 Apr 2024 |
| `impeachment` | news_event | First impeachment of Donald Trump, Second impeachment of Donald Trump | first Trump impeachment: inquiry 24 Sep 2019 to acquittal 5 Feb 2020; second: Capitol attack 6 Jan, impeached 13 Jan, acquitted 13 Feb 2021 (+1 month) |
| `capitol_attack` | news_event | January 6 United States Capitol attack, United States House Select Committee on the January 6 Attack | attack on the Capitol 6 Jan 2021 (+2 months); House select committee hearings from 9 Jun 2022; final report 19-22 Dec 2022 |
| `blm_protests` | news_event | George Floyd protests, Black Lives Matter | murder of George Floyd 25 May 2020 and the protests of summer 2020 (to end of Sep 2020) |
| `murder_hornets` | news_event | Asian giant hornet | NYT 'murder hornets' story 2 May 2020 (window 3 months) |
| `tiger_king` | news_event | Tiger King | Netflix 'Tiger King' released 20 Mar 2020 (window 3 months) |
| `stimulus` | news_event | Economic Impact Payment, CARES Act | CARES Act checks (passed 27 Mar 2020); Dec 2020 relief bill and American Rescue Plan checks (signed 11 Mar 2021) |
| `space_billionaires` | news_event | Blue Origin NS-16, Virgin Galactic Unity 22, Space tourism | Branson flight 11 Jul 2021, Bezos flight 20 Jul 2021, Inspiration4 15 Sep, Shatner flight 13 Oct 2021 |
| `crypto` | news_event | Bitcoin, Cryptocurrency bubble, Non-fungible token, Bankruptcy of FTX | Bitcoin bubble (peak 17 Dec 2017); 2021 boom (NFT sale 11 Mar 2021, Coinbase listing Apr 2021), crash May 2022, FTX collapse Nov 2022 |
| `supply_chain` | news_event | 2021–2023 global supply chain crisis | Ever Given blocks the Suez Canal 23 Mar 2021, port congestion and shortages through 2022 (2021-2023 global supply chain crisis) |
| `inflation` | news_event | 2021–2023 inflation surge, 2022–2023 United States egg shortage | US CPI inflation above 5% from May 2021 (peak 9.1% Jun 2022), Fed hikes from Mar 2022, egg shortage early 2023; window to end 2023 |
| `ukraine_war` | news_event | Russian invasion of Ukraine, Vladimir Putin, Volodymyr Zelenskyy | Russian build-up and invasion of Ukraine 24 Feb 2022 (window from two weeks before) to the end of the archive |
| `musk_twitter` | news_event | Acquisition of Twitter by Elon Musk, Elon Musk | Musk's Twitter stake disclosed 4 Apr 2022, offer 14 Apr, takeover 27 Oct 2022, rename to X 23 Jul 2023; window to end 2023 |
| `wordle` | news_event | Wordle | Wordle goes viral Jan 2022, bought by the NYT 31 Jan 2022 (window 6 months) |
| `oscars_slap` | news_event | Will Smith–Chris Rock slapping incident | Will Smith slaps Chris Rock at the Oscars 27 Mar 2022 (window 2 months) |
| `roe_dobbs` | news_event | Dobbs v. Jackson Women's Health Organization, Roe v. Wade | Dobbs draft leak 2 May 2022, decision 24 Jun 2022, to the midterms 8 Nov 2022 |
| `british_royals` | news_event | Death and state funeral of Elizabeth II, Coronation of Charles III and Camilla, Wedding of Prince Harry and Meghan Markle, Spare (memoir) | royal wedding 19 May 2018; Megxit 8 Jan 2020; Oprah interview 7 Mar 2021; Platinum Jubilee 2-5 Jun 2022; death of Elizabeth II 8 Sep 2022; 'Spare' 10 Jan 2023; coronation 6 May 2023 (scheduled events 4 weeks before to 2 weeks after; others 2 months) |
| `ai_chatbots` | news_event | ChatGPT, Generative artificial intelligence, OpenAI | ChatGPT released 30 Nov 2022; generative-AI news (GPT-4 14 Mar 2023, Altman firing Nov 2023) to the end of the archive |
| `taylor_swift` | news_event | Taylor Swift, The Eras Tour | Eras Tour opens 17 Mar 2023 (tour to Dec 2024); Kelce relationship from Sep 2023; Super Bowl LVIII 11 Feb 2024 |
| `barbenheimer` | news_event | Barbenheimer, Barbie (film), Oppenheimer (film) | Barbie and Oppenheimer released together 21 Jul 2023 (4 weeks before to 2 months after) |
| `ozempic` | news_event | Semaglutide | FDA lists semaglutide shortage 16 Aug 2022; weight-loss craze coverage 2023-24 |
| `trump_indictments` | news_event | Indictments against Donald Trump, Stormy Daniels–Donald Trump scandal | Stormy Daniels story (Mar-May 2018); Trump expects arrest 18 Mar 2023, Manhattan indictment 30 Mar 2023, federal 8 Jun, Georgia mugshot 24 Aug 2023, trial 2024 |
| `super_bowl` | news_event | Super Bowl LI, Super Bowl LII, Super Bowl LIII, Super Bowl LIV, Super Bowl LV, Super Bowl LVI, Super Bowl LVII, Super Bowl LVIII | annual Super Bowl (scheduled; 4 weeks before to 2 weeks after): 5 Feb 2017, 4 Feb 2018, 3 Feb 2019, 2 Feb 2020, 7 Feb 2021, 13 Feb 2022, 12 Feb 2023, 11 Feb 2024 |
| `olympics` | news_event | 2016 Summer Olympics, 2018 Winter Olympics, 2020 Summer Olympics, 2022 Winter Olympics | Olympic Games (4 weeks before opening to 2 weeks after closing): Rio 5-21 Aug 2016, PyeongChang 9-25 Feb 2018, Tokyo 23 Jul-8 Aug 2021, Beijing 4-20 Feb 2022 |
| `pokemon_go` | news_event | Pokémon Go | Pokemon Go released 6 Jul 2016 (window to end Oct 2016) |
| `spy_balloon` | news_event | 2023 Chinese balloon incident | Chinese balloon over the US from 28 Jan 2023, shot down 4 Feb 2023 (window 2 months) |
| `space_force` | news_event | United States Space Force | Trump orders a Space Force 18 Jun 2018, established 20 Dec 2019, Netflix series 29 May 2020 |
| `tiktok_social` | control | TikTok, Instagram, Influencer marketing | control topic (evergreen brand or fad): whole archive |
| `streaming` | control | Netflix | control topic (evergreen brand or fad): whole archive |
| `rideshare` | control | Uber | control topic (evergreen brand or fad): whole archive |
| `coffee_chains` | control | Starbucks | control topic (evergreen brand or fad): whole archive |
| `food_fads` | control | Gluten-free diet, Veganism | control topic (evergreen brand or fad): whole archive |
| `isis_syria` | news_event | Islamic State, Syrian civil war | ISIS and the Syrian war lead the Current Events portal in 2016-18; Baghuz, the last ISIS territory, fell 23 Mar 2019 |
| `north_korea` | persistent_politics | North Korea, Kim Jong Un | standing foreign-policy topic (nuclear tests 2016-17, summits 2018-19) |
| `obama` | persistent_politics | Barack Obama | president until 20 Jan 2017, then former president |
| `israel_gaza` | news_event | Gaza war, Gaza Strip | Gaza border protests from 30 Mar 2018; Gaza war from 7 Oct 2023 |
| `zika` | news_event | Zika virus | WHO emergency 1 Feb-18 Nov 2016 |
| `guns` | persistent_issue | Mass shooting | standing issue (mass shootings in the portal throughout) |
| `mpox` | news_event | Mpox | first UK case 7 May 2022; WHO emergency 23 Jul 2022-11 May 2023 |
| `trade_war` | news_event | China–United States trade war | steel tariffs Mar 2018 to the phase-one deal 15 Jan 2020 |
| `epstein` | news_event | Jeffrey Epstein | arrest 6 Jul 2019, death 10 Aug 2019; court documents released 3 Jan 2024 |
| `qanon` | persistent_politics | QAnon | Pizzagate Nov 2016, QAnon from Oct 2017 |
| `supreme_court` | persistent_politics | Supreme Court of the United States, Ruth Bader Ginsburg, Amy Coney Barrett | standing topic (Garland 2016, Gorsuch 2017, Ginsburg and Barrett 2020) |
| `chernobyl` | news_event | Chernobyl disaster | HBO series 6 May-3 Jun 2019 |
| `world_cup` | news_event | 2018 FIFA World Cup, 2022 FIFA World Cup | 2018 World Cup 14 Jun-15 Jul; 2022 World Cup 20 Nov-18 Dec |
| `millennials` | control | Millennials | generational culture; control topic |
| `facebook` | control | Facebook | brand; control topic |
| `star_wars` | control | Star Wars | film franchise; control topic |
| `afghanistan_war` | news_event | Taliban, War in Afghanistan (2001–2021), Afghan conflict | War in Afghanistan 7 Oct 2001-30 Aug 2021 (last US flight; Kabul fell 15 Aug 2021); archive start to end + 2 months |
| `depp_heard` | news_event | Johnny Depp, Amber Heard | Depp v. Heard trial 11 Apr-1 Jun 2022 (verdict), listed P5; + 2 months |
| `david_bowie` | news_event | David Bowie | died 10 Jan 2016 (listed P0); + 2 months |
| `muhammad_ali` | news_event | Muhammad Ali | died 3 Jun 2016 (listed P0); + 2 months |
| `alexandria_ocasio_cortez` | persistent_politics | Alexandria Ocasio-Cortez | living political figure / standing political subject: whole archive (wiki_rule) |
| `elton_john` | control | Elton John | entertainment work, celebrity, athlete or brand without a dated news event: control, whole archive (wiki_rule) |
| `kanye_west` | control | Kanye West | entertainment work, celebrity, athlete or brand without a dated news event: control, whole archive (wiki_rule) |
| `kim_kardashian` | control | Kim Kardashian | entertainment work, celebrity, athlete or brand without a dated news event: control, whole archive (wiki_rule) |
| `lady_gaga` | control | Lady Gaga | entertainment work, celebrity, athlete or brand without a dated news event: control, whole archive (wiki_rule) |
| `leonardo_dicaprio` | control | Leonardo DiCaprio | entertainment work, celebrity, athlete or brand without a dated news event: control, whole archive (wiki_rule) |
| `lionel_messi` | control | Lionel Messi | entertainment work, celebrity, athlete or brand without a dated news event: control, whole archive (wiki_rule) |
| `tom_brady` | control | Tom Brady | entertainment work, celebrity, athlete or brand without a dated news event: control, whole archive (wiki_rule) |
| `tom_cruise` | control | Tom Cruise | entertainment work, celebrity, athlete or brand without a dated news event: control, whole archive (wiki_rule) |
| `queens_gambit` | control | The Queen's Gambit (miniseries) | entertainment work, celebrity, athlete or brand without a dated news event: control, whole archive (wiki_rule) |
| `walking_dead` | control | The Walking Dead (TV series) | entertainment work, celebrity, athlete or brand without a dated news event: control, whole archive (wiki_rule) |
| `westworld` | control | Westworld (TV series) | entertainment work, celebrity, athlete or brand without a dated news event: control, whole archive (wiki_rule) |
| `handmaids_tale` | control | The Handmaid's Tale (TV series) | entertainment work, celebrity, athlete or brand without a dated news event: control, whole archive (wiki_rule) |
| `godzilla_vs_kong` | control | Godzilla vs. Kong | entertainment work, celebrity, athlete or brand without a dated news event: control, whole archive (wiki_rule) |
| `it_2017` | control | It (2017 film) | entertainment work, celebrity, athlete or brand without a dated news event: control, whole archive (wiki_rule) |
| `marvel_mcu` | control | Marvel Cinematic Universe, Marvel Cinematic Universe: Phase Four, Avengers: Endgame, Avengers: Infinity War, Black Panther (film), Black Panther: Wakanda Forever, Black Widow (2021 film), Captain America: Civil War, Captain Marvel (film), Doctor Strange in the Multiverse of Madness, Eternals (film), Shang-Chi and the Legend of the Ten Rings, Spider-Man: Far From Home, Spider-Man: No Way Home, Thor: Love and Thunder, WandaVision | entertainment work, celebrity, athlete or brand without a dated news event: control, whole archive (wiki_rule) |
| `dc_films` | control | Batman v Superman: Dawn of Justice, Suicide Squad (film), The Suicide Squad (film), Justice League (film), Zack Snyder's Justice League, Black Adam (film) | entertainment work, celebrity, athlete or brand without a dated news event: control, whole archive (wiki_rule) |
| `stranger_things` | control | Stranger Things, Stranger Things (TV series), Stranger Things (season 4) | entertainment work, celebrity, athlete or brand without a dated news event: control, whole archive (wiki_rule) |
