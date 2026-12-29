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
    label = "Net taxable income of non-commercial professions (art. 33-36), in EGP per year"
    reference = "Law No. 91 of 2005, art. 33-36, as amended by Laws No. 11 of 2013 and 30 of 2023"

    def formula(person, period, parameters):
        net = person("revenu_professions_avant_exoneration", period)
        return net - person("revenu_professions_exonere", period)


class revenu_professions_avant_exoneration(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Net income of non-commercial professions after donations, before the exemption of art. 36, in EGP"
    reference = "Law No. 91 of 2005, art. 33-35"

    def formula(person, period, parameters):
        recettes = person("recettes_professions_non_commerciales", period)
        net = person("revenu_professions_avant_dons", period)
        dons = person("dons_professions_deduits", period)
        return max_(net - dons, 0) * (recettes > 0)


class exoneration_debut_activite(Variable):
    value_type = bool
    entity = Person
    definition_period = YEAR
    label = (
        "Professional registered as an active member of a professional association in the field, within the "
        "exemption period of art. 36, item 5 (three years from the start of practice, extended by the training, "
        "public service and military periods; one year if graduated more than fifteen years before)"
    )
    reference = "Law No. 91 of 2005, art. 36, item 5"


class revenu_professions_exonere(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Income of non-commercial professions exempted in the first years of practice (art. 36, item 5), in EGP"
    reference = (
        "Law No. 91 of 2005, art. 36, item 5 (Official Gazette No. 23 تابع of 9 June 2005, p. 25), replaced by "
        "Law No. 11 of 2013, art. 2"
    )

    # 2005 text: the income is exempt, without ceiling, on condition of practising alone (or with exempt partners);
    # the condition is part of the input exoneration_debut_activite.
    def formula_2005_07_01(person, period, parameters):
        net = person("revenu_professions_avant_exoneration", period)
        return net * person("exoneration_debut_activite", period)

    # Law No. 11 of 2013 (tax period 2013): net income exempt up to 50,000 EGP a year.
    def formula_2013_01_01(person, period, parameters):
        net = person("revenu_professions_avant_exoneration", period)
        plafond = parameters(period).impot_revenu.professions.plafond_exoneration_debut_activite
        return min_(net, plafond) * person("exoneration_debut_activite", period)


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


class impots_fonciers_payes(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = (
        "Real estate taxes paid by the taxpayer (land tax and built property tax; real estate tax on built property "
        "since Law No. 196 of 2008), deductible under art. 45, in EGP per year"
    )
    reference = "Law No. 91 of 2005, art. 45"


class credit_impots_fonciers(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Real estate taxes credited against the income tax on real estate income (art. 45, until June 2010), in EGP"
    reference = "Law No. 91 of 2005, art. 45 (Official Gazette No. 23 تابع of 9 June 2005, p. 29)"

    # Original text: the original real estate taxes (Laws No. 113 of 1939 and 56 of 1954) are deducted from the tax
    # due under Part V of Book II (income from real estate), up to that tax. Reading: the tax due under Part V is
    # the share of the schedule tax in proportion to the net real estate income in total net income.
    def formula_2005_07_01(person, period, parameters):
        foncier = person("revenu_net_foncier", period)
        total = person("revenu_net_imposable", period)
        part = np.where(total > 0, foncier / np.where(total > 0, total, 1), 0)
        plafond = person("impot_revenu_bareme", period) * min_(part, 1)
        return min_(person("impots_fonciers_payes", period), plafond)

    # Law No. 73 of 2010, art. 16 (from 1 July 2010): the deduction is made from the base, no longer from the tax.
    def formula_2010_07_01(person, period, parameters):
        return person.empty_array()


class impots_fonciers_deduits(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Real estate taxes deducted from the net real estate income (art. 45, since July 2010), in EGP per year"
    reference = (
        "Law No. 91 of 2005, art. 45, as amended by Law No. 73 of 2010, art. 16 (Official Gazette No. 21 تابع of "
        "27 May 2010; in force 1 July 2010) and replaced by Law No. 196 of 2008, art. 3 (Official Gazette No. 25 "
        "مكرر (ج) of 23 June 2008, p. 3)"
    )

    # « from the base of the tax due under Part V of Book II, up to that tax »: read as a deduction from the net
    # real estate income, which it cannot exceed (no loss carried to the other categories).
    def formula_2010_07_01(person, period, parameters):
        return min_(person("impots_fonciers_payes", period), person("revenu_net_foncier", period))
