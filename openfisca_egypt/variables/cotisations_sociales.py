from openfisca_core.model_api import MONTH, Variable, max_, min_, set_input_divide_by_period

from openfisca_egypt.entities import Person


class affilie_assurance_sante_universelle(Variable):
    value_type = bool
    default_value = False
    entity = Person
    definition_period = MONTH
    label = "Covered by the comprehensive health insurance (Law No. 2 of 2018), whose contributions replace the sickness contribution"


class salaire_cotisation(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = "Monthly contribution wage (أجر الاشتراك), the wage within the floor and the ceiling"
    reference = "Law No. 148 of 2019, art. 1; implementing regulations, art. 53"

    def formula_2020_01(person, period, parameters):
        bornes = parameters(period).cotisations_sociales.salaire_cotisation
        salaire = person("salaire_de_base", period)
        return (salaire > 0) * min_(max_(salaire, bornes.plancher), bornes.plafond)


class cotisations_salariales(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    set_input = set_input_divide_by_period
    label = "Social insurance contributions paid by the employee (old age, end-of-service gratuity, sickness)"
    reference = "Law No. 148 of 2019, art. 19, 36 and 70"

    def formula_2020_01(person, period, parameters):
        taux = parameters(period).cotisations_sociales.taux_salarie
        assiette = person("salaire_cotisation", period)
        hors_ash = ~person("affilie_assurance_sante_universelle", period)
        return assiette * (taux.vieillesse + taux.fin_de_service + taux.maladie * hors_ash)

