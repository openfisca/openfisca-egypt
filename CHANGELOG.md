# Changelog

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
