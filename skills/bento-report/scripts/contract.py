"""Lightweight runtime structure checks; richer JSON Schema is for authoring tools."""
REQUIRED = {'hero': ['stats'], 'metric': ['value', 'label'], 'timeline': ['items'], 'tasks': ['items'], 'table': ['columns', 'rows'], 'projects': ['items'], 'feature': ['body'], 'callout': ['body'], 'trend': ['current', 'previous', 'previous_period', 'unit', 'direction', 'series'], 'target': ['unit', 'actual', 'target', 'domain', 'direction'], 'comparison': ['unit', 'before', 'after', 'before_label', 'after_label', 'before_period', 'after_period'], 'health': ['items'], 'delivery': ['planned', 'delivered', 'unplanned', 'unit'], 'roadmap': ['start', 'end', 'as_of', 'items'], 'risks': ['items'], 'scorecard': ['items'], 'summary': ['items'], 'workflow': ['before', 'after', 'outcome'], 'heatmap': ['rows', 'columns', 'unit', 'domain'], 'waterfall': ['start', 'changes', 'end', 'unit', 'start_label', 'end_label']}

def check(data):
    if not isinstance(data,dict): raise ValueError('Report must be a JSON object')
    if type(data.get('schema_version',1)) is not int or data.get('schema_version',1)!=1:
        raise ValueError('Unsupported report schema_version; use v1 or explicitly migrate the source')
    for key in ('title','period','summary','sources','cards'):
        if key not in data: raise ValueError('Report is missing '+key+'; add it to the source JSON')
    if not isinstance(data['cards'],list) or not data['cards']: raise ValueError('cards must be a nonempty list')
    for index,card in enumerate(data['cards']):
        if not isinstance(card,dict): raise ValueError('Card '+str(index+1)+' must be an object')
        label=card.get('id','at position '+str(index+1))
        for key in ('id','type','title','sources'):
            if key not in card: raise ValueError('Card '+repr(label)+' is missing '+key+'; add it before rendering')
        if card['type'] not in REQUIRED: raise ValueError('Card '+repr(label)+' has unknown type '+repr(card['type']))
        for key in REQUIRED[card['type']]:
            if key not in card: raise ValueError('Card '+repr(label)+' ('+card['type']+') is missing '+key+'; consult its component schema')
