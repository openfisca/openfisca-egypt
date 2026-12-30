from datetime import date

import numpy as np

from openfisca_core.model_api import YEAR, Variable, max_, min_, where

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


class valeur_locative_terres_agricoles(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = (
        "Rental value of agricultural land, as used for the land tax of Law No. 113 of 1939 (art. 38, item 1; until "
        "June 2013), in EGP per year"
    )
    reference = "Law No. 91 of 2005, art. 38, item 1 (Official Gazette No. 23 تابع of 9 June 2005, p. 26)"


class valeur_locative_vergers_proprietaire(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = (
        "Rental value of land under fruit orchards (productive, more than three feddans), ornamental, medicinal and "
        "aromatic plants (more than one feddan) and nurseries, farmed by the owner (art. 38, item 2; until June "
        "2013), in EGP per year"
    )
    reference = "Law No. 91 of 2005, art. 38, item 2 (Official Gazette No. 23 تابع of 9 June 2005, p. 26)"


class valeur_locative_vergers_locataire(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = (
        "Rental value of land under fruit orchards (productive, more than three feddans), ornamental, medicinal and "
        "aromatic plants (more than one feddan) and nurseries, farmed by a tenant (art. 38, item 2; until June "
        "2013), in EGP per year"
    )
    reference = "Law No. 91 of 2005, art. 38, item 2 (Official Gazette No. 23 تابع of 9 June 2005, p. 26)"


class valeur_locative_immeubles_batis(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = (
        "Rental value of built property not let under the Civil Code (rental value used for the tax of Law No. 56 of "
        "1954), the private residence of the taxpayer and his family excluded (art. 39; until June 2013), in EGP "
        "per year"
    )
    reference = "Law No. 91 of 2005, art. 39, first paragraph (Official Gazette No. 23 تابع of 9 June 2005, p. 27)"


class valeur_locative_terres_desertiques(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = (
        "Rental value of land cultivated in desert land, valued as agricultural land (art. 38, item 1), exempt for "
        "ten years from the date the land is considered productive (art. 43, item 2; until June 2013), in EGP per year"
    )
    reference = "Law No. 91 of 2005, art. 38, item 1 and art. 43, item 2 (Official Gazette No. 23 تابع of 9 June 2005, p. 26 and 28)"


class date_mise_en_production_terres_desertiques(Variable):
    value_type = date
    default_value = date(1970, 1, 1)
    entity = Person
    definition_period = YEAR
    label = (
        "Date on which the cultivated desert land is considered productive, set by the guiding criteria of a decision "
        "of the Minister of Finance with the Minister of Agriculture (art. 43, item 2)"
    )
    reference = "Law No. 91 of 2005, art. 43, item 2 (Official Gazette No. 23 تابع of 9 June 2005, p. 28)"


class part_exoneree_terres_desertiques(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Share of the year covered by the ten-year exemption of cultivated desert land (art. 43, item 2)"
    reference = "Law No. 91 of 2005, art. 43, item 2 (Official Gazette No. 23 تابع of 9 June 2005, p. 28)"

    # « for ten years beginning on the date the land is considered productive »: the year is exempt for the days
    # it shares with that period.
    def formula_2005_07_01(person, period, parameters):
        duree = parameters(period).impot_revenu.foncier.terres_desertiques.duree_exoneration
        debut = person("date_mise_en_production_terres_desertiques", period).astype("datetime64[D]")
        mois = debut.astype("datetime64[M]")
        fin = (mois + np.timedelta64(12 * int(duree), "M")).astype("datetime64[D]") + (
            debut - mois.astype("datetime64[D]")
        )
        debut_annee = np.datetime64(period.start.offset("first-of", "year").date, "D")
        fin_annee = np.datetime64(period.stop.date, "D") + np.timedelta64(1, "D")
        jours = (fin_annee - debut_annee).astype(int)
        commun = (np.minimum(fin, fin_annee) - np.maximum(debut, debut_annee)).astype(int)
        return np.clip(commun, 0, jours) / jours


class option_revenu_reel_foncier(Variable):
    value_type = bool
    entity = Person
    definition_period = YEAR
    label = (
        "The taxpayer opted for the income of all his agricultural land and built property (art. 38 and art. 39, "
        "first paragraph) on actual figures: request covering all of them, filed within the time limit of the annual "
        "return, with regular books (art. 40; until June 2013)"
    )
    reference = "Law No. 91 of 2005, art. 40 (Official Gazette No. 23 تابع of 9 June 2005, p. 27)"


class revenu_reel_foncier(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = (
        "Actual net income of all the agricultural land and built property otherwise valued on rental values "
        "(art. 38 and art. 39, first paragraph), from regular books, exempt desert land left out, under the option "
        "of art. 40, in EGP per year"
    )
    reference = "Law No. 91 of 2005, art. 40 (Official Gazette No. 23 تابع of 9 June 2005, p. 27)"


class revenu_net_foncier(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = (
        "Net income from real estate, in EGP: from July 2013 rents of built property let under the Civil Code and "
        "furnished units less a flat 50 % (art. 39 and 41, as replaced by Law No. 196 of 2008); before, also "
        "agricultural land and rental values of built property (art. 38 and 39)"
    )
    reference = (
        "Law No. 91 of 2005, art. 38, 39 and 41, as replaced or repealed by Law No. 196 of 2008 (applied from "
        "1 July 2013)"
    )

    # Option of art. 40: the actual income replaces the rental-value incomes of art. 38 and art. 39, first paragraph;
    # rents under the Civil Code (art. 39, third paragraph) and furnished units (art. 41) are already actual figures.
    # Exemption of art. 43, item 2: cultivated desert land is valued as agricultural land (item 1), outside the share
    # of the year covered by the ten-year exemption.
    # Art. 38, item 2, « 20 % of these incomes »: read as applying to the rental value (once for a tenant, twice for
    # an owner), not to the net income after another deduction.
    def formula_2005_07_01(person, period, parameters):
        foncier = parameters(period).impot_revenu.foncier
        loyers = person("loyers_immeubles_batis", period) * (1 - foncier.abattement)
        terres = person("valeur_locative_terres_agricoles", period) * (1 - foncier.terres_agricoles.abattement)
        vergers = foncier.vergers_plantes
        base_vergers = (
            person("valeur_locative_vergers_proprietaire", period) * vergers.multiple_proprietaire
            + person("valeur_locative_vergers_locataire", period) * vergers.multiple_locataire
        )
        batis = person("valeur_locative_immeubles_batis", period) * (1 - foncier.valeur_locative_batis.abattement)
        desertiques = (
            person("valeur_locative_terres_desertiques", period)
            * (1 - person("part_exoneree_terres_desertiques", period))
            * (1 - foncier.terres_agricoles.abattement)
        )
        forfaitaire = terres + base_vergers * (1 - vergers.abattement) + batis + desertiques
        reel = person("revenu_reel_foncier", period)
        return loyers + where(person("option_revenu_reel_foncier", period), reel, forfaitaire)

    # Law No. 196 of 2008 (art. 38 repealed, art. 39 rewritten), applied from 1 July 2013 (Decree-law No. 117 of
    # 2014, art. 1): only rents of built property let under the Civil Code and furnished units remain.
    def formula_2013_07_01(person, period, parameters):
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
