import numpy as np

from openfisca_core.errors import ParameterNotFoundError
from openfisca_core.model_api import ADD, YEAR, Variable, max_, min_

from openfisca_egypt.entities import Person


class revenu_net_imposable(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Total annual net income subject to the schedule of art. 8 (the four categories of art. 6), in EGP"
    reference = "Law No. 91 of 2005, art. 6, 8 and 45, as amended by Law No. 73 of 2010"

    def formula(person, period, parameters):
        # Each category is taken at zero at least: losses are not offset between categories in this version.
        return (
            person("revenu_net_salaires", period)
            + max_(person("benefice_commercial_industriel", period), 0)
            + person("revenu_net_professions", period)
            + person("revenu_net_foncier", period)
            - person("impots_fonciers_deduits", period)
        )


class revenu_net_salaires(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Net income from wages, after social insurance contributions, personal exemption and premiums, in EGP"
    reference = "Law No. 91 of 2005, art. 9, 13 and 72 bis"

    def formula(person, period, parameters):
        salaire = person("salaire_de_base", period, options=[ADD])
        cotisations = person("cotisations_salariales", period, options=[ADD])
        exoneration = parameters(period).impot_revenu.exoneration_personnelle
        primes = person("primes_assurance_exonerees", period)
        return max_(salaire - cotisations - exoneration - primes, 0)

    def formula_2024_01_01(person, period, parameters):
        # Law No. 30 of 2023 repeals art. 11: wages from other employers join the base of art. 8 (art. 72 bis).
        salaire = person("salaire_de_base", period, options=[ADD])
        cotisations = person("cotisations_salariales", period, options=[ADD])
        exoneration = parameters(period).impot_revenu.exoneration_personnelle
        primes = person("primes_assurance_exonerees", period)
        autres = person("salaire_autres_employeurs", period)
        return max_(salaire - cotisations - exoneration - primes, 0) + autres


class salaire_autres_employeurs(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Wages earned by a resident from entities other than the main employer, in EGP per year"
    reference = "Law No. 91 of 2005, art. 11 (until 2023) and art. 72 bis (from 2024)"


class impot_autres_employeurs(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Final tax of 10 % on wages from other employers, without deduction (art. 11), in EGP per year"
    reference = "Law No. 91 of 2005, art. 11, as replaced by Law No. 11 of 2013, art. 2; repealed by Law No. 30 of 2023"

    def formula_2005_07_01(person, period, parameters):
        taux = parameters(period).impot_revenu.autres_employeurs.taux
        return taux * person("salaire_autres_employeurs", period)

    def formula_2024_01_01(person, period, parameters):
        return person.empty_array()


class retenue_autres_employeurs(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = (
        "Withholding of 10 % on account by employers other than the main employer (art. 72 bis), credited "
        "against the tax of art. 8 settled by the main employer, in EGP per year"
    )
    reference = "Law No. 91 of 2005, art. 72 bis, added by Law No. 30 of 2023, art. 8"

    def formula_2024_01_01(person, period, parameters):
        taux = parameters(period).impot_revenu.autres_employeurs.taux
        return taux * person("salaire_autres_employeurs", period)


class primes_assurance(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = (
        "Contributions to private insurance funds and life, health and pension insurance premiums paid for the "
        "wage earner, spouse and minor children, in EGP per year"
    )
    reference = "Law No. 91 of 2005, art. 13, items 3-4"


class primes_assurance_exonerees(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Exempt part of the insurance contributions and premiums (art. 13, last paragraph), in EGP per year"
    reference = "Law No. 91 of 2005, art. 13, last paragraph, as replaced by Decree-law No. 53 of 2014, art. 1"

    # « Net income » read as the wage net of social insurance contributions, before the personal exemption.
    # The law in force on 1 January applies to the year: the ceiling of July 2014 applies from 2015.

    def formula_2005_07_01(person, period, parameters):
        p = parameters(period).impot_revenu.plafond_primes_assurance
        plafond = max_(p.taux * person("salaire_net_art13", period), p.montant)  # « whichever is greater »
        return min_(person("primes_assurance", period), plafond)

    def formula_2014_07_01(person, period, parameters):
        p = parameters(period).impot_revenu.plafond_primes_assurance
        plafond = min_(p.taux * person("salaire_net_art13", period), p.montant)  # « whichever is less »
        return min_(person("primes_assurance", period), plafond)


class salaire_net_art13(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Annual wage net of social insurance contributions, base of the ceiling of art. 13, in EGP"
    reference = "Law No. 91 of 2005, art. 13"

    def formula(person, period, parameters):
        salaire = person("salaire_de_base", period, options=[ADD])
        cotisations = person("cotisations_salariales", period, options=[ADD])
        return max_(salaire - cotisations, 0)


def impot_bareme_classes(revenu, bareme, classes, classe_superieure):
    """Tax of art. 8 by classes of total income (since Law No. 26 of 2020).

    Up to the first class threshold, the marginal schedule applies. In class j (rank of the first taxable
    bracket kept), the whole income up to the upper limit of that bracket is taxed at its rate, then the
    brackets above follow the schedule. Above the top-class threshold (since July 2023), the income is taxed
    at the lower rate up to the threshold and at the higher rate beyond."""
    seuils = np.array(bareme.thresholds, dtype=float)
    taux = np.array(bareme.rates, dtype=float)
    n = len(seuils)
    hauts = np.append(seuils[1:], np.inf)
    rang = np.zeros_like(revenu)
    for seuil, montant in zip(classes.thresholds, classes.amounts):
        rang = np.where(revenu > seuil, montant, rang)
    impot = np.zeros_like(revenu)
    for k in range(n):
        tranche = np.clip(np.minimum(revenu, hauts[k]) - seuils[k], 0, None)
        # rang 0 : barème marginal ; rang j : tranches de rang < j supprimées, la tranche j part de zéro
        part = np.where(
            rang == 0,
            taux[k] * tranche,
            np.where(k < rang, 0, np.where(k == rang, taux[k] * np.minimum(revenu, hauts[k]), taux[k] * tranche)),
        )
        impot = impot + part
    try:
        seuil_sup = classe_superieure.seuil
    except ParameterNotFoundError:  # pas de classe supérieure avant juillet 2023
        seuil_sup = None
    if seuil_sup is not None:
        haut = revenu > seuil_sup
        impot_sup = classe_superieure.taux_bas * np.minimum(revenu, seuil_sup) + classe_superieure.taux_haut * np.clip(
            revenu - seuil_sup, 0, None
        )
        impot = np.where(haut, impot_sup, impot)
    return impot


class impot_revenu(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Personal income tax due, after the credit for real estate taxes (art. 8 and 45), in EGP per year"
    reference = "Law No. 91 of 2005, art. 8 and 45"

    def formula_2005_07_01(person, period, parameters):
        return person("impot_revenu_bareme", period) - person("credit_impots_fonciers", period)


class impot_revenu_bareme(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Personal income tax on the schedule of art. 8, before the credit for real estate taxes, in EGP per year"
    reference = (
        "Law No. 91 of 2005, art. 8, as replaced by Decree-laws No. 51 of 2011 and 96 of 2015, Laws No. 11 of 2013, "
        "82 of 2017, 97 of 2018, 26 of 2020, 30 of 2023, 175 of 2023 and 7 of 2024"
    )

    def formula_2005_07_01(person, period, parameters):
        # Marginal schedule; from July 2017, reduction of the tax according to the highest bracket reached.
        # A year is computed with the law in force on 1 January (the same convention as from 2020).
        p = parameters(period).impot_revenu
        arrondi = p.arrondi
        revenu = np.floor(person("revenu_net_imposable", period) / arrondi) * arrondi
        impot = p.bareme.calc(revenu)
        # Barème de réduction vide avant juillet 2017 et après juin 2020.
        reduction = p.reduction.calc(revenu, right=True) if len(p.reduction.thresholds) else 0
        return impot * (1 - reduction)

    def formula_2020_07_01(person, period, parameters):
        p = parameters(period).impot_revenu
        arrondi = p.arrondi
        revenu = np.floor(person("revenu_net_imposable", period) / arrondi) * arrondi
        return impot_bareme_classes(revenu, p.bareme, p.classes, p.classe_superieure)


class impot_temporaire(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Temporary additional tax of 5 % on income above one million EGP, in EGP per year"
    reference = "Decree-law No. 44 of 2014, art. 1, as amended by Decree-law No. 96 of 2015, art. 3"
    # Tax year 2014 only: the end date is not stated by either text (see the parameter description).
    end = "2014-12-31"

    def formula_2014_01_01(person, period, parameters):
        # Same base as the schedule of art. 8 (total net income after the personal exemption, rounded down);
        # not added to impot_revenu.
        p = parameters(period).impot_revenu
        arrondi = p.arrondi
        revenu = np.floor(person("revenu_net_imposable", period) / arrondi) * arrondi
        return p.impot_temporaire.taux * max_(revenu - p.impot_temporaire.seuil, 0)
