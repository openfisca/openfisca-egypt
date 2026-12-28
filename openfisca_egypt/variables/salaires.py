from openfisca_core.model_api import MONTH, Variable, set_input_divide_by_period

from openfisca_egypt.entities import Person


class salaire_de_base(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    set_input = set_input_divide_by_period
    label = "Monthly gross wage of an employee, in EGP"
    reference = "Law No. 91 of 2005, art. 9 (wages); Law No. 148 of 2019, art. 1 (wage)"
