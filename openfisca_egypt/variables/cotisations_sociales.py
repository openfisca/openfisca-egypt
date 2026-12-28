from openfisca_core.model_api import MONTH, Enum, Variable, max_, min_, set_input_divide_by_period

from openfisca_egypt.entities import Person


class affilie_assurance_sante_universelle(Variable):
    value_type = bool
    default_value = False
    entity = Person
    definition_period = MONTH
    label = "Covered by the comprehensive health insurance (Law No. 2 of 2018), whose contributions replace the sickness contribution"


class CategorieSalarie(Enum):
    administration = "Civilian employee of the State administrative apparatus, public bodies and public institutions (art. 2, first, item 1)"
    secteur_public = "Employee of a public sector or public business sector unit (art. 2, first, item 2)"
    secteur_prive = "Private sector employee under the Labour Law (art. 2, first, item 3)"
    domestique_ou_famille = "Domestic worker outside households, or family member working for the employer (art. 2, first, items 4 and 5)"


class categorie_salarie(Variable):
    value_type = Enum
    possible_values = CategorieSalarie
    default_value = CategorieSalarie.secteur_prive
    entity = Person
    definition_period = MONTH
    label = "Category of employee within the first category of art. 2 of Law No. 148 of 2019"
    reference = "Law No. 148 of 2019, art. 2"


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



class cotisations_patronales(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    set_input = set_input_divide_by_period
    label = "Social insurance contributions paid by the employer (old age, gratuity, work injury, sickness, unemployment)"
    reference = "Law No. 148 of 2019, art. 19, 36, 46, 70, 85 and 86"

    def formula_2020_01(person, period, parameters):
        # Lowest work injury rate (0.5 %): the rise up to 1 % with the risk of the activity, and the halving
        # licensed to other employers by the Authority (art. 46), are not modelled.
        taux = parameters(period).cotisations_sociales.taux_employeur
        assiette = person("salaire_cotisation", period)
        hors_ash = ~person("affilie_assurance_sante_universelle", period)
        categorie = person("categorie_salarie", period)
        public = (categorie == CategorieSalarie.administration) + (categorie == CategorieSalarie.secteur_public)
        chomage = (categorie == CategorieSalarie.secteur_public) + (categorie == CategorieSalarie.secteur_prive)
        accident_especes = taux.accident_travail_especes * (1 - public * taux.abattement_accident_travail_secteur_public)
        return assiette * (
            taux.vieillesse
            + taux.fin_de_service
            + (taux.accident_travail_soins + taux.maladie_soins) * hors_ash
            + accident_especes
            + taux.maladie_indemnites * ~public
            + taux.chomage * chomage
        )
