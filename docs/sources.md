# Sources

| Input | Source |
|---|---|
| Jobs by profession and age | Eurostat (2025). [Labour Force Survey, Switzerland](https://doi.org/10.2908/LFSA_EGAIS) |
| Population, retirements, beginners | United Nations (2024). [World Population Prospects](https://population.un.org/wpp/) |
| Pay | BFS (2025). [Lohnstrukturerhebung 2024, table T17](https://dam-api.bfs.admin.ch/hub/api/dam/assets/36195847/master) |
| Immigration | BFS (2025). [Szenarien zur Bevölkerungsentwicklung 2025–2055](https://dam-api.bfs.admin.ch/hub/api/dam/assets/34687099/master); BFS (2026). [Population and migration 2025](https://www.seco.admin.ch/de/newnsb/eHho7S2A2revQdhyPSYmt) |
| Jobs of foreigners | BFS (2024). [Erwerbstätige Bevölkerung in den letzten 50 Jahren](https://www.profamilia.ch/images/Downloads/PublikationenSchweiz/P-Deutsch/BFS_Entwickl.%20erwerbst.%20Bevolkerung%20in%20den%20letzten%2050%20Jahren%20d.pdf) |
| Tasks open to AI | Eloundou et al. (2024). [GPTs are GPTs](https://arxiv.org/abs/2303.10130) |
| Protection of a job | [O*NET database](https://www.onetcenter.org/database.html); formula of Pizzinelli et al. (2023). [Labor market exposure to AI](https://doi.org/10.5089/9798400254802.001) |
| Speed of AI | Bick, Blandin, Deming. [Generative AI, time savings](https://fred.stlouisfed.org/series/RPSGENAITSALL). St. Louis Fed, 2026 |
| Robots | McKinsey Global Institute (2026). [Agents, robots, and us](https://www.mckinsey.com/mgi/our-research/agents-robots-and-us-how-ai-reshapes-work-and-skills-in-europe) |
| Economic growth | economiesuisse (2024). [Arbeitskräftepotenzial](https://www.economiesuisse.ch/de/dossier-politik/inlaendisches-arbeitskraeftepotenzial-besser-ausschoepfen) |
| Growth by profession | BLS (2026). [Employment projections 2025–2035](https://www.bls.gov/news.release/archives/ecopro_08272026.htm) (US data, no Swiss forecast by profession was available) |
| Care for older people | Merçay et al. (2021). [Obsan Bericht 03/2021](https://www.obsan.admin.ch/sites/default/files/2021-10/Obsan_03_2021_BERICHT_0.pdf) |
| Spending of households | BFS (2026). [Household budget survey 2024](https://www.bfs.admin.ch/en/newnsb/6f7-asx4KxXe) |
| Size of firms | BFS. [STATENT 2023](https://www.kmu.admin.ch/de/kmu-in-zahlen-firmen-und-beschaeftigte) |
| Job changes | BFS (2024). [Berufliche Mobilität 2023](https://dam-api.bfs.admin.ch/hub/api/dam/assets/32727684/master) |
| After a job loss | Fluder et al. (2017). [Berufliche Integration von arbeitslosen Personen](https://www.bfh.ch/dam/jcr:fa316ea1-823e-43d1-9714-a59fd8702080/Schlussbericht_berufl._Integration_Arbeitsloser_20170703.pdf); Oesch and Baumann (2015) for people over 60 |
| Pay and demand for workers | Lichter, Peichl, Siegloch (2015). [Own-wage elasticity of labor demand](https://econpapers.repec.org/RePEc:eee:eecrev:v:80:y:2015:i:c:p:94-119) |
| Pay and choice | Schweri, Hartog (2015). [Nursing college](https://docs.iza.org/dp9120.pdf); Beffy, Fougère, Maurel (2012). [Field of study](https://docs.iza.org/dp4127.pdf); Long et al. (2015). [College majors](https://econpapers.repec.org/RePEc:eee:ecoedu:v:49:y:2015:i:c:p:1-14) |

Own assumptions: reaction time of employers, pay rises where workers are missing, share of people who change their field,
concentration of job cuts, and the ranges of the inputs with basis C in `priors.csv`.

## Columns of `professions.csv`

| Column | Meaning |
|---|---|
| `group` | work with people, hands or information; managers |
| `jobs_thousand` | people at work, thousand |
| `ai_limit` | highest share of working time AI can save, with `ai_ability` = 50 |
| `ai_start` | share of working time saved by AI in mid-2026 |
| `share_retiring`, `share_beginners` | share of all retirements and of all beginners |
| `median_pay_chf` | median pay a month, full-time, francs |
| `saved_time_stays` | 1: saved time goes to patients or pupils |
| `job_cut_factor` | part of the saved time that can lead to fewer jobs |
| `growth_weight` | weight in economic growth |
| `share_public_admin`, `share_health_education` | share of jobs with these employers |
| `ai_exposed` | 1: one of the five fields most open to AI |
