from openfisca_core.model_api import MONTH, Variable, max_, set_input_divide_by_period

from openfisca_egypt.entities import Person


class conjointe_sans_revenu(Variable):
    value_type = bool
    default_value = False
    entity = Person
    definition_period = MONTH
    label = "The insured person has a non-working wife or a wife without fixed income (الزوجة غير العاملة أو التى ليس لها دخل ثابت)"
    reference = "Law No. 2 of 2018, table 1"


class nombre_personnes_a_charge_ash(Variable):
    value_type = int
    default_value = 0
    entity = Person
    definition_period = MONTH
    label = "Number of dependants or children (معال أو ابن) covered through the insured person"
    reference = "Law No. 2 of 2018, table 1"


class cotisation_ash_salarie(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    set_input = set_input_divide_by_period
    label = "Comprehensive health insurance contribution paid by the employee, for himself and his dependants"
    reference = "Law No. 2 of 2018, art. 40 and table 1"

    def formula_2020_01(person, period, parameters):
        # Before 2020 the contribution wage is that of Law No. 79 of 1975, not modelled.
        p = parameters(period).assurance_sante_universelle
        assiette = person("salaire_cotisation", period)
        affilie = person("affilie_assurance_sante_universelle", period)
        taux = (
            p.taux_salarie
            + p.taux_conjointe * person("conjointe_sans_revenu", period)
            + p.taux_personne_a_charge * person("nombre_personnes_a_charge_ash", period)
        )
        return affilie * assiette * taux


class cotisation_ash_employeur(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    set_input = set_input_divide_by_period
    label = "Comprehensive health insurance contribution paid by the employer for an employee"
    reference = "Law No. 2 of 2018, art. 40 and table 2"

    def formula_2020_01(person, period, parameters):
        # The minimum of table 2 is applied per employee, a reading of « وبحد أدنى خمسون جنيهًا شهريًا ».
        p = parameters(period).assurance_sante_universelle
        assiette = person("salaire_cotisation", period)
        affilie = person("affilie_assurance_sante_universelle", period)
        return affilie * (assiette > 0) * max_(p.taux_employeur * assiette, p.minimum_employeur)
