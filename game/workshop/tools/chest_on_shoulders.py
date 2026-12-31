"""Land the completed bench work on the lowered chest."""
BASE = "chest_base"
DOWN = dict(machine="chest_lift", state=dict(lowered=True))


def build(chest, doc, steps, trip, lowered):
    base = doc["assemblies"][BASE]
    def page(stage, chapter, title, goal, slots, actions, context, view=(.5,.45,1), **extra):
        rows = steps.setdefault(stage, [chapter, []])[1]
        rows.append([BASE, len(base["manual"])])
        diagram = dict(title=title, sources=slots or context, context=context if slots else [],
                       offsets={}, direction=view, up=[0,1,0], context_padding=.06)
        base["manual"].append(dict(title=title, goal=goal, slots=slots, objectives=actions,
                                   view="components", diagram_views=[diagram], **extra))

    page("chest_lower", "Lower the frame", "Send it down again", "Lower the frame into the pit.",
         [], [dict(op="operate", machine="chest_lift", command="down")], ["chest_beam","frame_side_r","frame_side_l"],
         completed_by=dict(any=[DOWN]))
