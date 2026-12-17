"""
Fills the site with demo content so visitors see a lively feed without signing up.

    python manage.py seed_demo --photos ~/Documents/Bryan/Projects/demo-photos
    python manage.py seed_demo --from-cloudinary        # reuse images already in Cloudinary
    python manage.py seed_demo --photos … --reset     # delete the demo content first

Creates 8 demo members across the houses (one of them is the public demo login),
gives each house a description, posts one picture per photo with a title and
caption, and adds comments, likes and follows between the members. Every demo
member has an @demo.gameoffeeds.app email, which is how --reset finds them.
"""

DEMO_EMAIL_DOMAIN = 'demo.gameoffeeds.app'

HOUSES = {
    'Stark': 'Grey skies, long winters and people who keep their word.',
    'Lannister': 'Gold, lions and very long memories.',
    'Targaryen': 'Ash, embers and the oldest stories in the realm.',
    'Baratheon': 'Storms, antlers and a stubborn streak.',
    'Greyjoy': 'Salt, iron and the open sea.',
    'Tyrell': 'Roses, gardens and quiet ambition.',
    'Martell': 'Sun, sand and patience.',
}

# (username, display name, house, bio). The first one is the public demo login.
MEMBERS = [
    ('demo', 'Demo Visitor', 'Stark', 'Just looking around the realm. Feel free to like and comment.'),
    ('lyra.frost', 'Lyra Frost', 'Stark', 'Wolf at heart. Mountains, snow and the quiet before a storm.'),
    ('corin.goldhand', 'Corin Goldhand', 'Lannister', 'Collector of fine things and finer views.'),
    ('seren.ashborn', 'Seren Ashborn', 'Targaryen', 'Chasing sunsets that look like dragonfire.'),
    ('tomas.stormvale', 'Tomas Stormvale', 'Baratheon', 'If there is a storm, I am already outside photographing it.'),
    ('maren.saltwind', 'Maren Saltwind', 'Greyjoy', 'Born on the coast. The sea is my favourite colour.'),
    ('elise.rosewood', 'Elise Rosewood', 'Tyrell', 'Gardens, markets and long dinners with good company.'),
    ('darin.sunreach', 'Darin Sunreach', 'Martell', 'Desert roads and slow afternoons in the shade.'),
]

# Titles and captions, used in order with the photos (cycling if there are more photos)
POSTS = [
    ('Dawn on the Wall', 'Woke up before everyone else just to catch this light.'),
    ('Ember Tide', 'The sky went from gold to ember in about four minutes.'),
    ('The Long Road North', 'Three days of riding and this was the view every morning.'),
    ('Market Day', 'Spices, silks and far too many people. Loved every second.'),
    ('Storm over the Bay', 'Stayed out a little too long for this one. Worth it.'),
    ('Old Stones', 'These walls have seen more winters than any of us.'),
    ('Salt and Iron', 'Low tide, cold wind, perfect morning.'),
    ('Garden Walk', 'Found a quiet corner nobody else seemed to know about.'),
    ('First Snow', 'The whole valley went silent overnight.'),
    ('Golden Hour', 'Some evenings the city really does look made of gold.'),
    ('Ashfall', 'Smoke from the far hills turned everything amber.'),
    ('Harbour Lights', 'The ships come in late and the lanterns stay on all night.'),
    ('Into the Woods', 'The forest path everyone warned me about. It was lovely.'),
    ('Feast Night', 'Long tables, loud stories and the best bread in the realm.'),
    ('Watchtower', 'Climbed every one of these steps. My legs remember.'),
    ('Still Water', 'Not a single ripple on the lake this morning.'),
    ('Red Cliffs', 'The cliffs glow like coals just before sunset.'),
    ('Mist on the River', 'Could barely see the other bank. Felt like another world.'),
    ('Under the Sun', 'Hot enough to fry an egg on the stones.'),
    ('Northern Lights', 'Stayed up until three for this. No regrets.'),
    ('The Crossing', 'Fog rolling in just as we reached the bridge.'),
    ('Rose Season', 'Every wall in the city is covered in them right now.'),
    ('Iron Sky', 'Grey, heavy clouds and a sea to match.'),
    ('Hearth', 'Nothing beats a fire after a long day on the road.'),
    ('Last Light', 'The final minute of sun before the hills took it.'),
]

COMMENTS = [
    'This is stunning.',
    'Where was this taken?',
    'Adding this to my list of places to visit.',
    'The colours here are unreal.',
    'Now I want to go back.',
    'You always find the best light.',
    'This feels like a painting.',
    'Wow. Just wow.',
    'I was there last summer, it looks even better in person.',
    'Saving this one.',
    'How early did you have to get up for this?',
    'Perfect timing.',
    'This made my morning.',
    'The realm is beautiful.',
    'More of these, please.',
]
