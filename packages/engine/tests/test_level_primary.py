"""A level is named by the storey others join, never by one that joined it."""
from typehaus.model.plan import PlanModel
from typehaus.model.project import Project, Storey
from typehaus.quantities import ft


def test_joined_storey_below_does_not_name_the_level():
    plan = PlanModel.model_construct(project=Project.model_construct(buildings=()), storeys=(
        Storey(tag="main", elevation=ft(0), default_ceiling_height=ft(8)),
        Storey(tag="garage", level="main", elevation=ft(-1), default_ceiling_height=ft(8)),
    ))
    assert [(p.tag, [s.tag for s in here]) for p, here in plan.levels()] == [
        ("main", ["main", "garage"])]
