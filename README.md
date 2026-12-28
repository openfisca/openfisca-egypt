# OpenFisca Egypt

OpenFisca model of the Egyptian tax and benefit system.

Version 0.1 covers:

- the **personal income tax** on wages (Law No. 91 of 2005): personal exemption (art. 13), schedule of
  art. 8 with the classes of total income, from July 2020 (Laws No. 26 of 2020, 30 of 2023, 175 of 2023
  and 7 of 2024);
- the **social insurance contributions of employees** (Law No. 148 of 2019): contribution wage between a
  floor and a ceiling, old age (9 %), end-of-service gratuity (1 %) and sickness (1 %) shares.

Every parameter value cites the text that sets it, read in the *Official Gazette* (الجريدة الرسمية) where
available; the legal analysis is documented in the [Egypt Tax-Benefit Guide](https://public-policy-guides.github.io/egypt/).

## Install and test

```sh
uv sync --extra dev
uv run openfisca test --country-package openfisca_egypt tests
```

## License

AGPL-3.0.
