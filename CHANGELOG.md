# Changelog

## 0.13.0

* Real estate income before Law No. 196 of 2008 (applied from 1 July 2013), read on the *Official Gazette* No. 23 تابع
  of 9 June 2005, p. 27-28; used for the years up to 2013 included (law in force on 1 January):
  - option of art. 40: `option_revenu_reel_foncier` (request covering all the agricultural land and built property,
    filed within the time limit of the annual return, with regular books) and `revenu_reel_foncier` (actual net
    income); under the option, the actual income replaces the rental-value incomes of art. 38 and art. 39, first
    paragraph, in `revenu_net_foncier`;
  - exemption of art. 43, item 2: `valeur_locative_terres_desertiques` and
    `date_mise_en_production_terres_desertiques`; land cultivated in desert land is exempt for ten years from the date
    it is considered productive (parameter `impot_revenu.foncier.terres_desertiques.duree_exoneration`), the year
    being exempt for the days it shares with that period (`part_exoneree_terres_desertiques`), and is otherwise valued
    as agricultural land (art. 38, item 1, less 30 %).
* Art. 44 (statement of the land and built property owned, filed with the real estate tax collection office): a
  reporting duty without effect on the tax, not modelled.

## 0.12.0

* Real estate income of Law No. 91 of 2005 before its rewriting by Law No. 196 of 2008 (art. 38 repealed, art. 39
  rewritten; applied from 1 July 2013 under Decree-law No. 117 of 2014, art. 1), read on the *Official Gazette* No. 23
  تابع of 9 June 2005, p. 26-27. New inputs, used for the years up to 2013 included (law in force on 1 January):
  - `valeur_locative_terres_agricoles` (art. 38, item 1): rental value of the land tax of Law No. 113 of 1939, less
    30 % (parameter `impot_revenu.foncier.terres_agricoles.abattement`);
  - `valeur_locative_vergers_proprietaire` and `valeur_locative_vergers_locataire` (art. 38, item 2: fruit orchards of
    more than three feddans, ornamental, medicinal and aromatic plants of more than one feddan, nurseries): the
    income is once the rental value for a tenant and twice for an owner
    (`impot_revenu.foncier.vergers_plantes.multiple_locataire` = 1, `.multiple_proprietaire` = 2), less 20 %
    (`impot_revenu.foncier.vergers_plantes.abattement`);
  - `valeur_locative_immeubles_batis` (art. 39, first paragraph): rental value of the tax of Law No. 56 of 1954 for
    built property not let under the Civil Code, less 40 % (`impot_revenu.foncier.valeur_locative_batis.abattement`),
    the private residence of the taxpayer and his family being left out of the input.
* `revenu_net_foncier` adds these incomes until the 2013 tax year included (law in force on 1 January); from 2014
  (rewritten law applied from 1 July 2013)
  only rents under the Civil Code and furnished units remain, as before.
* Not modelled: option of art. 40 (income on actual figures, with regular books), exemption of desert land for ten
  years (art. 43, item 2), art. 44 declaration.

## 0.11.0

* Exemption of professionals in their first years of practice (art. 36, item 5 of Law No. 91 of 2005), new input
  `exoneration_debut_activite` (registered active member of a professional association, within the exemption period):
  - 2005 text (*Official Gazette* No. 23 تابع of 9 June 2005, p. 25): income exempt without ceiling, on condition of
    practising alone (condition included in the input);
  - Law No. 11 of 2013, art. 2 (*Official Gazette* No. 20 مكرر of 18 May 2013), applied from the tax period 2013
    (art. 1, item 3): net income exempt up to 50,000 EGP a year (parameter
    `impot_revenu.professions.plafond_exoneration_debut_activite`).
* New variables `revenu_professions_avant_exoneration` and `revenu_professions_exonere`; `revenu_net_professions`
  subtracts the exempt income.
* Not modelled: items 1 (educational establishments, repealed by Law No. 114 of 2008) and 2-4 (income of authors and
  translators, university teaching material, plastic artists), exempt income that is simply not entered.

## 0.10.0

* Real estate taxes paid (art. 45 of Law No. 91 of 2005), new input `impots_fonciers_payes`:
  - until June 2010 (years up to 2010), credited against the tax due under Part V of Book II (income from real
    estate), up to that tax (*Official Gazette* No. 23 تابع of 9 June 2005, p. 29; wording kept by Law No. 196 of
    2008, art. 3): new variable `credit_impots_fonciers`;
  - from 1 July 2010 (years from 2011), deducted from the base instead of the tax (Law No. 73 of 2010, art. 16,
    *Official Gazette* No. 21 تابع of 27 May 2010): new variable `impots_fonciers_deduits`, subtracted in
    `revenu_net_imposable`.
* `impot_revenu` is now the schedule tax (`impot_revenu_bareme`, former formulas) less `credit_impots_fonciers`.
* Reading choices: the "tax due under Part V" is the share of the schedule tax in proportion to the net real estate
  income in total net income; after 2010, the deduction is capped at the net real estate income (no loss carried to
  the other categories).

## 0.9.1

* Metadata only: bracket values of `impot_revenu.bareme`, `.classes` and `.reduction` written as `{value: x}`
  (the short form `date: value` is refused by json-model 5.2.0, so the parameter explorer could not be built);
  unit `rank` (used by `impot_revenu.classes`) declared in `units.yaml`. No change in values.

## 0.9.0

* Donations deducted from the net income of non-commercial professions (art. 34 of Law No. 91 of 2005, read on the
  *Official Gazette* No. 23 تابع of 9 June 2005, p. 24): donations to the government, local administrative units and
  public legal persons up to the net annual income (`dons_organismes_publics`); donations and grants to registered
  associations and foundations, supervised schools and hospitals and research institutions up to 10 % of it
  (`dons_associations`, parameter `impot_revenu.professions.plafond_dons_associations`). New intermediate variable
  `revenu_professions_avant_dons`; `revenu_net_professions` now subtracts `dons_professions_deduits`.
* Reading choice: "net annual income" of art. 34 read as the net income of the profession after the deduction of
  art. 33. Donations against other categories of income are not deductible (art. 34, para. 2).

## 0.8.2

* Metadata only: references for `impot_revenu.classe_superieure.seuil` (Law No. 26 of 2020, Law No. 30 of 2023)
  and `impot_revenu.impot_temporaire.seuil` / `.taux` (Decree-laws No. 44 of 2014 and No. 96 of 2015), and a title
  (`index.yaml`) for the node `impot_revenu.autres_employeurs`.

## 0.8.1

* Add `openfisca_egypt/units.yaml`, the units used by the parameters (`/1`, `currency-EGP`) and the time units,
  required by the OpenFisca explorer (json-model).

## 0.8.0

* Non-wage income in total net income (art. 6 of Law No. 91 of 2005); wage income moves to the new variable
  `revenu_net_salaires`, and `revenu_net_imposable` adds the four categories:
  * commercial and industrial activities: net profit entered as computed (`benefice_commercial_industriel`;
    the rules of art. 17-30 are not modelled);
  * non-commercial professions (art. 32-35): gross income less actual costs when regular books are kept, otherwise
    a flat 10 % (art. 35, parameter `impot_revenu.professions.frais_forfaitaires`); contributions to the
    association's pension scheme and life and health premiums deducted up to 3,000 EGP a year, then, from Law
    No. 30 of 2023 (in force 16 June 2023), up to 15 % of net income or 10,000 EGP, whichever is less (art. 33,
    parameters `impot_revenu.professions.plafond_cotisations.montant` and `.taux`);
  * built real estate: rents actually received under the Civil Code and for furnished units, less a flat 50 %
    (art. 39 and 41, parameter `impot_revenu.foncier.abattement`).
* Reading choices: each category is taken at zero at least (no offset of losses between categories, no carry
  forward); "net taxable income" of art. 33 read as the net income of the profession before this deduction; the
  law in force on 1 January applies to the year. Not modelled: the deduction of the built real estate tax from
  the income tax (art. 45), agricultural land and rental values before Law No. 196 of 2008, exemptions of art. 36
  (new professionals, authors), donations (art. 34).

## 0.7.0

* Wages earned by a resident from entities other than the main employer (new input `salaire_autres_employeurs`):
  until 2023, final tax of 10 % without any deduction (art. 11 of Law No. 91 of 2005, as replaced by Law No. 11 of
  2013, art. 2), variable `impot_autres_employeurs`, outside the schedule; from 1 January 2024, art. 11 is repealed
  and the wages join the base of art. 8 settled by the main employer, after a 10 % withholding on account by the
  other employers (art. 72 bis, Law No. 30 of 2023, art. 2, 8 and 10), variable `retenue_autres_employeurs`.
  New parameter `impot_revenu.autres_employeurs.taux`.
* Reading choice: the personal exemption and the insurance premiums are deducted from the main wage only; any
  unused part is not carried to the wages from other employers.

## 0.6.0

* Ceiling on the exempt contributions to private insurance funds and life, health and pension insurance premiums
  (art. 13, items 3-4 and last paragraph, of Law No. 91 of 2005): 15 % of net income or 3,000 EGP, whichever is
  greater; from 1 July 2014, 15 % or 10,000 EGP, whichever is less (Decree-law No. 53 of 2014, art. 1,
  *Official Gazette* No. 26 مكرر (أ) of 30 June 2014, p. 3). New input `primes_assurance`, variables
  `primes_assurance_exonerees` (deducted in `revenu_net_imposable`) and `salaire_net_art13`, parameters
  `impot_revenu.plafond_primes_assurance.taux` and `.montant`.
* Reading choices: "net income" is the wage net of social insurance contributions, before the personal exemption;
  the law in force on 1 January applies to the year, so the July 2014 ceiling applies from 2015.

## 0.5.0

* Temporary additional tax of 5 % on the part of income above one million EGP (Decree-law No. 44 of 2014,
  art. 1, *Official Gazette* No. 22 مكرر (ج) of 4 June 2014), new variable `impot_temporaire` and parameters
  `impot_revenu.impot_temporaire.seuil` and `.taux`, on the base of the schedule of art. 8; not added to
  `impot_revenu`.
* Tax year 2014 only. The end date is not stated: Decree-law No. 44 of 2014 set three years "from the current
  tax period", Decree-law No. 96 of 2015 (art. 3) one year "from the current tax year"; the readings "2014
  only", "2015 only" and "fiscal year 2015/16" all exist. The doctrine of the Egyptian Tax Authority has not
  been read. Corporate profits, also covered by the decree-law, are not modelled.

## 0.4.0

* Schedules of art. 8 of Law No. 91 of 2005 before July 2020, read in the *Official Gazette*: Law No. 91 of 2005
  (10 / 15 / 20 % above 5,000 EGP), Decree-law No. 51 of 2011 (25 % above 10 million EGP), Law No. 11 of 2013
  (brackets to 30,000 and 45,000 EGP, 25 % above 250,000 EGP), Decree-law No. 96 of 2015 (zero-rate band 6,500 EGP,
  22.5 % above 200,000 EGP), Laws No. 82 of 2017 and 97 of 2018 (zero-rate band 7,200 then 8,000 EGP).
* New parameter `impot_revenu.reduction`: reduction of the tax by 80 / 40 / 5 % (2017), then 85 / 45 / 7.5 % (2018)
  according to the highest bracket reached, none above 200,000 EGP.
* Rounding of total net income down to ten pounds from 2005.
* Not modelled: the temporary tax of 5 % above 1 million EGP (Decree-law No. 44 of 2014, end date not stated),
  contributions of Law No. 79 of 1975 before 2020, the year 2005 (Law No. 157 of 1981 on 1 January).

## 0.3.0

* Comprehensive health insurance contributions (Law No. 2 of 2018, art. 40 and tables 1-2, *Official Gazette*
  pp. 46-47), for employees covered in their governorate, from 2020 on the contribution wage of Law No. 148 of
  2019: employee 1 %, plus 3 % for a non-working wife or a wife without fixed income and 1 % for each dependant
  or child; employer 4 % (3 % sickness, 1 % work injury), at least 50 EGP a month per employee.
* New variables `conjointe_sans_revenu`, `nombre_personnes_a_charge_ash`, `cotisation_ash_salarie`,
  `cotisation_ash_employeur`; they are not added to `cotisations_salariales` and `cotisations_patronales`.
* Not modelled: the 7 % yearly rise of fixed amounts (note under table 4), whose scope and starting year the
  law does not state; the other contributors of table 1 (self-employed, pensioners, Law No. 112 of 1980
  workers with a family cap of 7 %); years before 2020.

## 0.2.0

* Employer social insurance contributions (Law No. 148 of 2019, art. 19, 36, 46, 70, 85 and 86), from 2020:
  old age 12 %, end-of-service gratuity 1 %, work injury 1 % medical care (outside the comprehensive health
  insurance) and 0.5 % cash benefits (halved for the State and the public sector), sickness 3 % medical care
  (outside the comprehensive health insurance) plus 0.25 % wage compensation for items 3 to 5 of art. 2,
  unemployment 1 % for items 2 and 3 of art. 2.
* New variable `categorie_salarie` (items of the first category of art. 2).
* Not modelled: the rise of the work injury rate up to 1 % with the risk of the activity (no published scale),
  the halvings licensed by the Authority (art. 46 and 70).

## 0.1.0

* First version (MOD-30, lot 1).
* Personal income tax on wages (Law No. 91 of 2005): personal exemption (art. 13) from 2005, schedule of art. 8
  with classes of total income from July 2020 (Laws No. 26 of 2020, 30 of 2023, 175 of 2023, 7 of 2024).
* Employee social insurance contributions (Law No. 148 of 2019): contribution wage within the floor and ceiling,
  2020-2026; old age, end-of-service gratuity and sickness shares.
* Test cases consistent with the Egypt Tax-Benefit Guide.
* Release process: the CI checks that the version number and this changelog are updated when functional files
  change, and publishes each new version on PyPI with a git tag when merged into `main`.
