import numpy as np

from openfisca_core.model_api import YEAR, Variable, max_, min_

from openfisca_egypt.entities import Person


class benefice_commercial_industriel(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Net profit of commercial and industrial activities (art. 17-30), entered as computed, in EGP per year"
    reference = "Law No. 91 of 2005, art. 17-30"


class recettes_professions_non_commerciales(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Gross income of non-commercial professions practised independently (art. 32), in EGP per year"
    reference = "Law No. 91 of 2005, art. 32, as amended by Decree-law No. 53 of 2014"


class frais_professions_non_commerciales(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Actual costs of non-commercial professions, backed by regular accounts (art. 33 and 35), in EGP per year"
    reference = "Law No. 91 of 2005, art. 33 and 35"


class comptabilite_reguliere(Variable):
    value_type = bool
    entity = Person
    definition_period = YEAR
    label = "The professional keeps regular books (actual costs deducted; otherwise a flat share of gross income)"
    reference = "Law No. 91 of 2005, art. 35"


class cotisations_primes_professions(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = (
        "Contributions to the professional association's pension scheme and life and health insurance premiums of "
        "the professional, spouse and minor children (art. 33), in EGP per year"
    )
    reference = "Law No. 91 of 2005, art. 33"


class revenu_net_professions(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Net income of non-commercial professions (art. 33-35), in EGP per year"
    reference = "Law No. 91 of 2005, art. 33 and 35, as amended by Law No. 30 of 2023"

    def formula(person, period, parameters):
        recettes = person("recettes_professions_non_commerciales", period)
        net = person("revenu_professions_avant_dons", period)
        dons = person("dons_professions_deduits", period)
        return max_(net - dons, 0) * (recettes > 0)


class revenu_professions_avant_dons(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Net income of non-commercial professions after association contributions and premiums, before donations"
    reference = "Law No. 91 of 2005, art. 33 and 35, as amended by Law No. 30 of 2023"

    def formula(person, period, parameters):
        net = person("revenu_professions_avant_cotisations", period)
        deduction = person("cotisations_primes_professions_deduites", period)
        return max_(net - deduction, 0)


class dons_organismes_publics(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = (
        "Donations paid by the professional to the government, local administrative units and public legal persons "
        "(art. 34), in EGP per year"
    )
    reference = "Law No. 91 of 2005, art. 34"


class dons_associations(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = (
        "Donations and grants paid by the professional to registered Egyptian associations and foundations, "
        "educational institutions and hospitals under government supervision and Egyptian scientific research "
        "institutions (art. 34), in EGP per year"
    )
    reference = "Law No. 91 of 2005, art. 34"


class dons_professions_deduits(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Donations deducted from the net income of non-commercial professions (art. 34), in EGP per year"
    reference = "Law No. 91 of 2005, art. 34"

    # « Net annual income » read as the net income of the profession after the deduction of art. 33.
    def formula_2005_07_01(person, period, parameters):
        net = person("revenu_professions_avant_dons", period)
        taux = parameters(period).impot_revenu.professions.plafond_dons_associations
        publics = min_(person("dons_organismes_publics", period), net)
        associations = min_(person("dons_associations", period), taux * net)
        return min_(publics + associations, net)


class revenu_professions_avant_cotisations(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Net income of non-commercial professions before association contributions and premiums, in EGP"
    reference = "Law No. 91 of 2005, art. 33 and 35"

    def formula(person, period, parameters):
        recettes = person("recettes_professions_non_commerciales", period)
        reels = person("frais_professions_non_commerciales", period)
        forfait = parameters(period).impot_revenu.professions.frais_forfaitaires * recettes
        frais = np.where(person("comptabilite_reguliere", period), reels, forfait)
        return max_(recettes - frais, 0)


class cotisations_primes_professions_deduites(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Deducted part of the association contributions and premiums of professionals (art. 33), in EGP"
    reference = "Law No. 91 of 2005, art. 33, as replaced by Law No. 30 of 2023"

    # The law in force on 1 January applies to the year: the ceiling of Law No. 30 of 2023 applies from 2024.

    def formula_2005_07_01(person, period, parameters):
        plafond = parameters(period).impot_revenu.professions.plafond_cotisations.montant
        return min_(person("cotisations_primes_professions", period), plafond)

    def formula_2023_06_16(person, period, parameters):
        p = parameters(period).impot_revenu.professions.plafond_cotisations
        # « 15 % of net taxable income »: read as the net income of the profession before this deduction.
        plafond = min_(p.taux * person("revenu_professions_avant_cotisations", period), p.montant)
        return min_(person("cotisations_primes_professions", period), plafond)


class loyers_immeubles_batis(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Rents actually received for built property let under the Civil Code and for furnished units, in EGP"
    reference = "Law No. 91 of 2005, art. 39 and 41, as replaced by Law No. 196 of 2008"


class revenu_net_foncier(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Net income from built real estate: rents less a flat 50 % for all costs (art. 39 and 41), in EGP"
    reference = "Law No. 91 of 2005, art. 39 and 41, as replaced by Law No. 196 of 2008"

    def formula_2005_07_01(person, period, parameters):
        abattement = parameters(period).impot_revenu.foncier.abattement
        return person("loyers_immeubles_batis", period) * (1 - abattement)
