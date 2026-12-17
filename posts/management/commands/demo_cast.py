"""
The Game of Feeds cast for the demo: characters from the realm posting like
influencers, using pictures already uploaded to the project's Cloudinary account
(by their public id, so nothing is uploaded again).

Captions and bios are original. Used by: python manage.py seed_demo --cast
"""

# username: (display name, house or None, bio, avatar public id or None)
CAST = {
    'demo': ('Demo Visitor', 'Stark', 'Just visiting the realm. Like, comment and follow as much as you want.', None),
    'jon.snow': ('Jon Snow', 'Stark', 'Lord Commander. Knows nothing, posts anyway. Cold-weather content creator.', 'egvc4jwdwlviuhqe7zm8'),
    'daenerys': ('Daenerys', 'Targaryen', 'Mother of dragons, breaker of chains, collector of titles. DMs open for alliances.', 'm0f8uvyegwzpitcweu7d'),
    'tyrion': ('Tyrion', 'Lannister', 'I drink, I post, I give unsolicited advice. Hand of whoever is winning.', 'dt0xjc6gazu6cyx41glr'),
    'cersei': ('Cersei', 'Lannister', 'Queen. Wine enthusiast. Every comment is noted. Every single one.', 'w2e2iekmtroafc2egtfv'),
    'jaime': ('Jaime', 'Lannister', 'Knight, twin, left-handed since recently. Working on my redemption arc.', 'yhbgzdccnreoecvdiilh'),
    'bran': ('Bran', 'Stark', 'I already know what you are going to comment.', 'adtwvgzscnpwfjo4ba1f'),
    'night.king': ('The Night King', None, 'Winter is my brand. Big on long walks and bigger entrances. No comment.', 'bz4jo4ysvdsseutz1dmo'),
}

# (author, image public id, title, caption)  — oldest first
POSTS = [
    ('bran', 'adtwvgzscnpwfjo4ba1f', 'Old friends', 'Visited my favourite tree. The old gods have been very quiet lately. Suspiciously quiet.'),
    ('night.king', 'ivclvixxrem6shiepv8t', 'Squad goals', 'The crew is assembled. Heading south for the winter. Literally.'),
    ('jon.snow', 'zcgti28jwut3wj1niotf', 'Training arc', 'Focusing on my footwork. Big event coming up up north.'),
    ('daenerys', 'srilmfhyv7esewm73kfn', 'Home renovation', 'Moved into the family castle. The previous owners left in a hurry.'),
    ('tyrion', 'gjclz4gkkwypicg18ifs', 'Tasting notes', 'A full-bodied red with hints of plotting. Pairs well with a long council meeting.'),
    ('cersei', 'w2e2iekmtroafc2egtfv', 'Candlelit evening', 'Quiet night in. Nobody was invited, and nobody was missed.'),
    ('night.king', 'odws5y4h0heuicicb596', 'Personal best', 'Threw a spear further than ever today. Coach says form was perfect.'),
    ('jaime', 'yhbgzdccnreoecvdiilh', 'New hand, who dis', 'Still getting used to the gold one. Typing this took forty minutes.'),
    ('daenerys', 'xzwugydcl7abcmlvjm6g', 'Beach meeting', 'Productive meeting with my new advisor. He talks a lot, but he is usually right.'),
    ('jon.snow', 'upsdzflrf5gmtcxtoqpb', 'Fireside with Sam', 'Me and my best friend, just hanging out. He has read every book. Every one.'),
    ('cersei', 'uom0gnlygvu2nvlplp79', 'Bodyguard appreciation', 'My bodyguard does not talk, does not eat and does not take days off. Ten out of ten.'),
    ('tyrion', 'dt0xjc6gazu6cyx41glr', 'Not my weapon of choice', 'They handed me a sword. I prefer words. They are sharper and far lighter.'),
    ('jaime', 'xe0tt5eccnn3ppkjmebm', 'Throwback', 'Old photo from a family visit to Winterfell. I regret several things about this trip.'),
    ('night.king', 'bz4jo4ysvdsseutz1dmo', 'Big entrance', 'You only get one chance to make a first impression. I made a few thousand.'),
    ('daenerys', 'm0f8uvyegwzpitcweu7d', 'Plus one', 'Brought someone special home to meet the dragons. They approved. Mostly.'),
    ('jaime', 'navd8df9nytnyjfrsxby', 'Family first', 'Reunited with my twin. Some of you will have opinions. Keep them.'),
    ('cersei', 'osqgrddloiot5kwkfbtc', 'New chair', 'Finally found a chair that suits me. Uncomfortable, pointy, and all mine.'),
    ('jon.snow', 'egvc4jwdwlviuhqe7zm8', 'Dragon season', 'Learning to ride. My aunt says I am a natural. Wait. My aunt?'),
    ('daenerys', 'acl6qbb601dlrfpuztae', 'Wings out', 'When the dragons insist on being in every photo.'),
    ('cersei', 'game-of-feeds-cover_nwqesa', 'Scrolling the realm', 'Reading your comments from the throne. Yes, all of them.'),
]

# Short, original comments: (commenter, text) picked by the script for random posts
COMMENTS = [
    ('tyrion', 'I have questions, but I will save them for the next small council.'),
    ('tyrion', 'Someone pour this person a drink.'),
    ('cersei', 'Noted.'),
    ('cersei', 'Interesting choice. I will remember it.'),
    ('jon.snow', 'This is fine. Probably.'),
    ('jon.snow', 'Winter is very much still coming, just so everyone knows.'),
    ('daenerys', 'Bend the knee and I might like this.'),
    ('daenerys', 'The dragons say hi.'),
    ('jaime', 'Things I do for likes.'),
    ('jaime', 'Clapping, slowly, with one hand.'),
    ('bran', 'I saw this coming.'),
    ('bran', 'I already liked this three years ago.'),
    ('night.king', '...'),
    ('demo', 'This is incredible.'),
    ('demo', 'Saving this one.'),
]
