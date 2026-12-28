# OpenFisca Egypt

OpenFisca model of the Egyptian tax and benefit system.

Version 0.4 covers:

- the **personal income tax** on wages (Law No. 91 of 2005): personal exemption (art. 13), schedule of
  art. 8 from July 2005 (marginal schedules of 2005, 2011, 2013 and 2015; tax reduction by highest bracket of
  2017-2018; classes of total income from July 2020, Laws No. 26 of 2020, 30 of 2023, 175 of 2023 and 7 of 2024);
  a year is computed with the law in force on 1 January;
- the **social insurance contributions of employees** (Law No. 148 of 2019): contribution wage between a
  floor and a ceiling, old age (9 %), end-of-service gratuity (1 %) and sickness (1 %) shares;
- the **social insurance contributions of employers** (same law), by category of employee: old age (12 %),
  gratuity (1 %), work injury (1 % medical care, 0.5 % cash benefits, halved in the public sector), sickness
  (3 % medical care, plus 0.25 % in the private sector), unemployment (1 %, not for the State administration);
- the **comprehensive health insurance** contributions of covered employees (Law No. 2 of 2018, from 2020):
  employee 1 %, plus 3 % for a wife without income and 1 % per dependant; employer 4 %, at least 50 EGP a month.

Every parameter value cites the text that sets it, read in the *Official Gazette* (الجريدة الرسمية) where
available; the legal analysis is documented in the [Egypt Tax-Benefit Guide](https://public-policy-guides.github.io/egypt/).

## Install and test

```sh
uv sync --extra dev
uv run openfisca test --country-package openfisca_egypt tests
```

## License

AGPL-3.0.
