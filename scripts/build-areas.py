#!/usr/bin/env python3
"""Build the local SEO pages, sitemap.xml and llms.txt.

    python3 scripts/build-areas.py && python3 scripts/version-assets.py

Writes:
  website/smash-burgers/                       hub: every area we serve
  website/smash-burgers/<area>/                one page per neighborhood or city
  website/best-smash-burgers-los-angeles/      "best smash burger in LA"
  website/halal-burgers-los-angeles/           halal burgers in Los Angeles
  website/sitemap.xml, website/llms.txt
It also adds "Areas we serve", "Best smash burgers in LA" and "Halal burgers in LA" links to the footer of every page.

The header, footer and business details are copied from website/find-us/index.html, so edit
those there. Prices, hours and catering numbers below repeat what the other pages say: if they
change, change them here too and rerun.
"""
import datetime, html, json, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'website')
SITE = 'https://waxsmashburgers.com'
TODAY = datetime.date.today().isoformat()
MAPS = 'https://www.google.com/maps/search/?api=1&amp;query=WAX+smash+burgers+11321+National+Blvd+Los+Angeles'
PHONE, TEL = '(909) 349-5175', 'tel:+19093495175'
HOURS = [('Monday', 'Closed'), ('Tuesday', '5 PM to 11 PM'), ('Wednesday', '5 PM to 11 PM'),
         ('Thursday', '5 PM to midnight'), ('Friday', '5 PM to midnight'),
         ('Saturday', '5 PM to midnight'), ('Sunday', 'Closed')]
HOURS_LINE = 'Tuesday and Wednesday 5 to 11 PM, Thursday through Saturday 5 PM to midnight'
MENU = [('WAX Single', '$8, or $12 as a combo with fries and a drink'),
        ('WAX Double', '$11, or $15 as a combo'),
        ('WAX Triple', '$14, or $18 as a combo'),
        ('Loaded fries', '$9. Fries under a smashed patty, cheese, grilled onions and sauce.'),
        ('Add-ons', 'Beef bacon $2, fried egg $1, jalapeños free.')]
BURGER = 'Halal beef, American cheese, WAX sauce, pickles, grilled onions and lettuce.'
TRAVEL = "WAX Smash Burgers charges a travel fee for events more than 10 miles from West LA, starting at $100. We'll confirm the final fee when we send your invoice."

IMG = {
    'tent': ('tent-canopy-dusk', [640, 1150], 1150, 280, 'Maroon WAX canopy reading Halal Smash Burgers at dusk on National Boulevard', ''),
    'event': ('event-night', [640, 780], 780, 540, 'WAX tent lit up at a backyard party at night, with guests standing around it', 'object-position:60% 45%'),
    'patty': ('griddle-patty', [640, 1125], 1125, 1500, 'Smashed beef patty searing on a steel griddle beside one topped with cheese', 'object-position:50% 15%'),
    'double': ('burger-double-closeup', [640, 1200], 1200, 1432, 'Close view of a double smash burger with melted cheese and grilled onions', 'object-position:50% 45%'),
    'loaded': ('loaded-fries', [640, 1200], 1200, 1468, 'Tray of fries topped with chopped patty, cheese, grilled onions and sauce, with pickles and jalapeños', 'object-position:50% 62%'),
    'line': ('prep-line-burgers', [640, 1120], 1120, 845, 'Row of checkered paper trays with cheeseburgers, grilled onions and fries on the WAX prep line', ''),
    'cheese': ('griddle-cheese', [640, 1125], 1125, 1500, 'Two patties on the griddle, each under a slice of American cheese', 'object-position:50% 90%'),
    'jalapeno': ('burger-jalapeno', [640, 1200], 1200, 1042, 'Smash burger with crisp-edged beef, melted cheese, pickles, jalapeños and orange WAX sauce', ''),
    'bacon': ('burger-bacon-double', [640, 1124], 1124, 1500, 'Two crisp-edged patties under melted cheese and beef bacon on a toasted bun', 'object-position:50% 62%'),
    'buns': ('prep-line-buns', [640, 1200], 1200, 673, 'Toasted buns lined up in checkered paper trays, ready to be filled', ''),
}

# kind 'near': people can drive to the stand, so the page leads with the stand and adds catering.
# kind 'far': South Bay and beyond, so the page leads with catering and adds the stand.
AREAS = [
    dict(slug='sawtelle', name='Sawtelle', kind='near', prep='on', img='patty',
         lead="The stand is at the south end of Sawtelle Blvd, where it meets National. If you're on Sawtelle, you're already on the way.",
         h2='Sawtelle, meet the smash burger',
         paras=["Sawtelle is one of the best food streets in Los Angeles, packed with ramen, boba and dessert spots between Olympic and Santa Monica Blvd. Keep heading south on Sawtelle, past the 10, and you'll reach the maroon WAX tent at National Blvd.",
                "We do one thing: halal smash burgers, pressed thin on a hot steel griddle so the edges go crisp, then stacked with American cheese, WAX sauce, pickles, grilled onions and lettuce. Every burger is smashed when you order it."],
         more=["After dinner on Sawtelle, WAX is the late stop: we're open until 11 PM on Tuesday and Wednesday, and until midnight Thursday through Saturday."],
         faqs_more=[('Is there halal food on Sawtelle?', "Yes. WAX Smash Burgers is a halal smash burger stand at the south end of Sawtelle Blvd, at National. The beef is halal, the bacon is beef bacon, and there's no pork on the menu.")],
         faq=('How far is WAX from Sawtelle Japantown?', "We're on the same street. Head south on Sawtelle Blvd, cross under the 10, and we're at the corner of National Blvd."),
         near=['west-la', 'palms', 'mar-vista', 'westwood']),
    dict(slug='west-la', name='West LA', kind='near', prep='in', img='tent',
         lead="WAX is a West LA stand, right at National and Sawtelle in 90064. Look for the maroon tent from 5 PM, Tuesday through Saturday.",
         h2='The West LA smash burger',
         paras=["West LA is home. Our tent goes up every evening the stand is open at 11321 National Blvd, on the corner of Sawtelle, just off the 405 and the 10.",
                "Neighbors stop by for a WAX Double on the way home, a late Friday triple, or loaded fries to share. The beef is halal, the burgers are smashed to order, and the line moves fast."],
         more=["We stay open late for West LA: until 11 PM on Tuesday and Wednesday, and until midnight Thursday through Saturday. For parties and office events, catering is $20 per person for a double smash burger, fries and a drink."],
         faqs_more=[('Where can I get cheap, good burgers in West LA?', 'At WAX Smash Burgers, National and Sawtelle. A WAX Single is $8 and a WAX Double is $11, and fries and a drink add $4. Every burger is halal beef, smashed to order.'), ('Is there a smash burger stand near the 405 and the 10?', 'Yes. WAX Smash Burgers is a smash burger stand at National Blvd and Sawtelle in West LA, right by where the 405 and the 10 meet. Look for the maroon tent from 5 PM, Tuesday through Saturday.'), ('Where can I get food late at night in West LA?', "WAX is open until 11 PM on Tuesday and Wednesday, and until midnight Thursday through Saturday, at National and Sawtelle.")],
         faq=('Is there parking near the stand?', "Most guests park on the nearby streets around National and Sawtelle. Check the posted signs, since rules change from block to block."),
         near=['sawtelle', 'palms', 'mar-vista', 'century-city']),
    dict(slug='palms', name='Palms', kind='near', img='double',
         lead="National Blvd runs right through Palms, and it runs right to us. WAX is at National and Sawtelle, a short drive west.",
         h2='Palms, stay on National',
         paras=["Palms has apartments, students and late nights. When the craving hits after dark, take National Blvd west to the corner of Sawtelle and look for the maroon tent.",
                "We're open until 11 PM on Tuesday and Wednesday, and until midnight Thursday through Saturday. Every burger is halal beef, smashed to order on the griddle while you wait."],
         faq=('How late is WAX open near Palms?', "WAX Smash Burgers is open until 11 PM Tuesday and Wednesday, and until midnight Thursday through Saturday. It's closed Sunday and Monday."),
         near=['west-la', 'culver-city', 'mar-vista', 'sawtelle']),
    dict(slug='mar-vista', name='Mar Vista', kind='near', img='jalapeno',
         lead="Mar Vista is a short drive from the WAX stand at National and Sawtelle. Halal smash burgers, cooked when you order.",
         h2='Mar Vista, head north',
         paras=["Mar Vista knows good food. The Sunday farmers market on Grand View is a neighborhood ritual. For a smash burger, head north to National Blvd and find our tent at the corner of Sawtelle.",
                "Grab a WAX Double for dinner, or bring the kids for singles and fries. If you're planning a Mar Vista block party or birthday, we can bring the whole stand to you."],
         faq=('Can WAX cater a block party in Mar Vista?', "Yes. WAX Smash Burgers catering is $20 per person for a double smash burger, fries and a drink. WAX Smash Burgers has a 100 guest catering minimum during booth hours. At all other times, the minimum is 50 guests."),
         near=['palms', 'venice', 'culver-city', 'west-la']),
    dict(slug='culver-city', name='Culver City', kind='near', img='cheese',
         lead="From Downtown Culver City to the studios, WAX is a short drive away at National and Sawtelle in West LA.",
         h2='Culver City, a short drive over',
         paras=["Culver City has the studios, Downtown's restaurants and plenty of offices. When you want a burger cooked on the spot, WAX is just west at National and Sawtelle.",
                "We also bring the griddle to Culver City: wrap parties, office lunches and backyard birthdays. Each guest gets a halal double smash burger, fries and a drink, cooked to order."],
         faq=('Does WAX cater office lunches in Culver City?', "Yes. Weekday lunches are outside our booth hours, so offices with fewer than 100 people can ask. Catering is $20 per person."),
         near=['palms', 'mar-vista', 'fox-hills', 'west-la']),
    dict(slug='santa-monica', name='Santa Monica', kind='near', img='line',
         lead="Santa Monica to National and Sawtelle is a quick drive. Halal smash burgers, cooked fresh every order.",
         h2='Santa Monica, worth the short drive',
         paras=["Santa Monica has the pier, the Promenade and a lot of places to eat. It doesn't have many halal smash burgers. Head east to West LA, and you'll find our tent at National and Sawtelle.",
                "Bring a group after the beach, or let us cater your Santa Monica office, school or party with the full stand: tent, griddle and crew."],
         faq=('Is WAX Smash Burgers halal?', "Yes. WAX Smash Burgers is a halal smash burger stand. The beef is halal, and the bacon is beef bacon. There's no pork on the menu."),
         near=['west-la', 'brentwood', 'venice', 'mar-vista']),
    dict(slug='brentwood', name='Brentwood', kind='near', img='bacon',
         lead="Brentwood to the WAX stand is a straight drive south. Halal smash burgers at National and Sawtelle.",
         h2='Brentwood, come down the hill',
         paras=["Brentwood has San Vicente, the Country Mart and the Getty up the hill. For a crisp-edged smash burger, come south to West LA and find our tent at National and Sawtelle.",
                "Private parties in Brentwood are our kind of event. We set up the tent in the driveway or backyard and smash every burger to order for your guests."],
         faq=('Can you set up at a home in Brentwood?', "Yes. We bring the tent, griddle and crew, and cook in a driveway, backyard or courtyard. Tell us about the space in your request."),
         near=['westwood', 'santa-monica', 'west-la', 'sawtelle']),
    dict(slug='westwood', name='Westwood', kind='near', img='double',
         lead="From UCLA and Westwood Village, WAX is a short drive south at National and Sawtelle.",
         h2='Westwood, dinner is south of the 10',
         paras=["Westwood runs on UCLA schedules and late study nights. When you want a real burger, head south toward the 10 to the corner of National and Sawtelle.",
                "Student groups, club events and dorm parties can book WAX too. Every guest gets a halal double smash burger, fries and a drink, cooked to order."],
         more=["WAX is the halal choice near campus: halal beef, beef bacon and no pork on the menu, so the whole group can order. We're open until midnight Thursday through Saturday, which works for late study nights."],
         faqs_more=[('Where can I get a burger near UCLA?', 'At WAX Smash Burgers, a smash burger stand about 2.5 miles south of Westwood Village at National and Sawtelle. Halal beef, smashed to order, open until midnight Thursday through Saturday.'), ('Is there a halal burger near UCLA?', "Yes. WAX Smash Burgers is a halal smash burger stand at National and Sawtelle, a short drive south of campus. The beef is halal and there's no pork on the menu.")],
         faq=('Do you cater UCLA student groups?', "Yes. WAX Smash Burgers catering is $20 per person. WAX Smash Burgers has a 100 guest catering minimum during booth hours. At all other times, the minimum is 50 guests."),
         near=['brentwood', 'century-city', 'sawtelle', 'west-la']),
    dict(slug='century-city', name='Century City', kind='near', img='line',
         lead="Century City's towers are a short drive from the WAX stand at National and Sawtelle in West LA.",
         h2='Century City, off the clock',
         paras=["Century City is offices, the mall and a long workday. After it, a halal smash burger is a short drive west at National and Sawtelle.",
                "For the office, we cater lunches, team events and building parties. We cook in a lot or courtyard and hand every guest a double smash burger, fries and a drink."],
         more=["Office catering is simple to budget: $20 per person, the same for every guest, with a double smash burger, fries and a drink. The beef is halal, and vegetarian guests can have a veggie or Beyond Meat burger."],
         faqs_more=[('Where can I get a halal burger near Century City?', "At WAX, a short drive west at 11321 National Blvd, on the corner of Sawtelle. The beef is halal and there's no pork on the menu.")],
         faq=('Can you cater in a Century City office building?', "Often, yes. We need space for a tent and griddle, usually a parking lot, courtyard or plaza. Check with building management and tell us what they allow."),
         near=['beverly-hills', 'westwood', 'west-la', 'brentwood']),
    dict(slug='venice', name='Venice', kind='near', img='jalapeno',
         lead="Venice to West LA is a quick drive. WAX smashes halal burgers to order at National and Sawtelle.",
         h2='Venice, burgers after the boardwalk',
         paras=["Venice has Abbot Kinney, the canals and the boardwalk. When the sun goes down, drive inland to National and Sawtelle for a smash burger with crisp edges and melted American cheese.",
                "We also cater Venice parties, gallery nights and weddings, cooked live under our maroon tent."],
         faq=('How late is WAX open?', "WAX Smash Burgers is open until 11 PM Tuesday and Wednesday, and until midnight Thursday through Saturday. It's closed Sunday and Monday."),
         near=['mar-vista', 'santa-monica', 'marina-del-rey', 'playa-vista']),
    dict(slug='playa-vista', name='Playa Vista', kind='near', img='cheese',
         lead="Playa Vista's offices and neighborhoods are a short drive from WAX at National and Sawtelle.",
         h2='Playa Vista, lunch for the whole office',
         paras=["Playa Vista is full of tech offices and young families. For dinner, drive north to West LA and find our tent at National and Sawtelle.",
                "For the office, WAX catering is built for a crowd: $20 per person for a double smash burger, fries and a drink, smashed to order in your lot or courtyard."],
         faq=('Do you cater tech company events in Playa Vista?', "Yes. Weekday lunches fall outside our booth hours, so smaller teams can ask too. Larger events of 100 or more can book any day."),
         near=['westchester', 'marina-del-rey', 'culver-city', 'playa-del-rey']),
    dict(slug='marina-del-rey', name='Marina del Rey', kind='near', img='event',
         lead="From the harbor to National and Sawtelle is a short drive. Halal smash burgers, cooked fresh.",
         h2='Marina del Rey, off the water',
         paras=["Marina del Rey is boats, the harbor and long evenings. For a burger after a day on the water, drive north to West LA and find WAX at National and Sawtelle.",
                "Hosting on the marina? We cater parties and gatherings, with every burger smashed to order on site."],
         faq=('Can WAX cater a party in Marina del Rey?', "Yes. We need a spot for our tent and griddle. Catering is $20 per person for a double smash burger, fries and a drink."),
         near=['venice', 'playa-del-rey', 'playa-vista', 'mar-vista']),
    dict(slug='playa-del-rey', name='Playa del Rey', kind='near', img='tent',
         lead="Playa del Rey to the WAX stand in West LA is a short drive north. Halal smash burgers, cooked to order.",
         h2='Playa del Rey, worth the trip',
         paras=["Playa del Rey is quiet beaches, the Ballona wetlands and a small-town feel. When you want a smash burger, head north to National and Sawtelle.",
                "For beach parties and family events, we bring the tent and griddle to you."],
         faq=('Can WAX cater a beach party in Playa del Rey?', "We need a spot for the tent and griddle, so a backyard, lot or park area with permission works best. Tell us about the space in your request."),
         near=['westchester', 'marina-del-rey', 'playa-vista', 'el-segundo']),
    dict(slug='westchester', name='Westchester', kind='near', img='patty',
         lead="From LMU and Westchester to National and Sawtelle is a short drive. Halal smash burgers, made to order.",
         h2='Westchester, north on the 405',
         paras=["Westchester has LMU, LAX next door and plenty of families. When you want a smash burger, head north to West LA, where our tent stands at National and Sawtelle.",
                "LMU groups, schools and churches in Westchester can book WAX catering, with burgers cooked live for every guest."],
         faq=('Do you cater LMU events?', "Yes. WAX Smash Burgers catering is $20 per person for a double smash burger, fries and a drink. WAX Smash Burgers has a 100 guest catering minimum during booth hours and a 50 guest minimum at other times."),
         near=['playa-vista', 'playa-del-rey', 'fox-hills', 'inglewood']),
    dict(slug='fox-hills', name='Fox Hills', kind='near', img='double',
         lead="Fox Hills to the WAX stand is a quick drive. Halal smash burgers at National and Sawtelle in West LA.",
         h2='Fox Hills, a quick hop west',
         paras=["Fox Hills sits by the Westfield Culver City mall, between the 405 and Culver City. Head north and west to National and Sawtelle for a burger smashed to order.",
                "Apartment community events and office parties nearby can book the full WAX stand."],
         faq=('Where exactly is WAX?', "11321 National Blvd, Los Angeles, CA 90064, at the corner of Sawtelle. Look for the maroon tent."),
         near=['culver-city', 'westchester', 'palms', 'inglewood']),
    dict(slug='beverly-hills', name='Beverly Hills', kind='near', img='bacon',
         lead="Beverly Hills to the WAX stand is a short drive southwest. Halal smash burgers at National and Sawtelle.",
         h2='Beverly Hills, a burger without the reservation',
         paras=["Beverly Hills has Rodeo Drive, long lunches and white-tablecloth dining. When you want a crisp-edged smash burger instead, drive southwest past Century City to our tent at National and Sawtelle.",
                "We also cater Beverly Hills home parties, bar and bat mitzvahs, and office events. We set up the tent and griddle and smash every burger to order for your guests."],
         faq=('Can you cater a private party at a home in Beverly Hills?', "Yes. We bring the tent, griddle and crew, and cook in a driveway, backyard or courtyard. Tell us about the space in your request."),
         near=['century-city', 'westwood', 'west-la', 'brentwood']),
    # South Bay and beyond: catering first.
    dict(slug='inglewood', name='Inglewood', kind='far', img='event',
         lead="Halal smash burgers cooked live at your Inglewood event. $20 per person for a double burger, fries and a drink.",
         h2='Inglewood events, cooked on site',
         paras=["Inglewood is home to SoFi Stadium and the Kia Forum, and it hosts big gatherings of its own: family reunions, church events, graduations and block parties. WAX brings the tent and griddle and smashes every burger to order.",
                "Every guest gets a halal double smash burger, fries and a drink. We cook from the time you choose until the last guest is served."],
         faq=('Do you cater church and community events in Inglewood?', "Yes. WAX Smash Burgers has a 100 guest catering minimum during booth hours. On Sundays, Mondays and before 5 PM, the minimum is 50 guests."),
         near=['hawthorne', 'westchester', 'fox-hills', 'lawndale']),
    dict(slug='hawthorne', name='Hawthorne', kind='far', img='line',
         lead="Halal burger catering for Hawthorne offices, schools and parties. $20 per person, cooked to order.",
         h2='Hawthorne, lunch off the griddle',
         paras=["Hawthorne has aerospace campuses, schools and busy neighborhoods. WAX catering fits all of them: we set up in your lot or courtyard and serve a hot double smash burger to every guest.",
                "Office lunches on weekdays fall outside our booth hours, so the minimum is 50 guests. Events of 100 or more can book any day."],
         faq=('Can you cater a lunch for an aerospace or tech team in Hawthorne?', "Yes. Tell us the headcount, the serving window and where we can set up. We'll confirm details and send an invoice."),
         near=['inglewood', 'lawndale', 'el-segundo', 'gardena']),
    dict(slug='lawndale', name='Lawndale', kind='far', img='cheese',
         lead="Halal smash burgers at your Lawndale party, cooked live by the WAX crew. $20 per person.",
         h2='Lawndale parties, done right',
         paras=["Lawndale sits between Hawthorne and Redondo Beach, a close-knit city of families and backyard celebrations. WAX brings the tent and griddle so the host can enjoy the party.",
                "Each guest gets a halal double smash burger, fries and a drink. Vegetarian guests can have a veggie or Beyond Meat burger instead."],
         faq=('Do you have vegetarian options?', "Yes. Vegetarian guests can have a veggie burger or a Beyond Meat smash burger instead of the beef burger."),
         near=['hawthorne', 'redondo-beach', 'gardena', 'torrance']),
    dict(slug='el-segundo', name='El Segundo', kind='far', img='patty',
         lead="Halal smash burger catering for El Segundo offices and events. $20 per person, smashed to order.",
         h2='El Segundo, feed the office',
         paras=["El Segundo pairs a small-town Main Street with big aerospace and corporate offices. WAX catering works for both: a company lunch in the lot or a party at home.",
                "We bring the tent, griddle and crew. Every guest gets a halal double smash burger, fries and a drink, cooked when they order."],
         faq=('How far ahead should we book?', "As early as you can, since dates fill up. Send a request with your date, time and headcount, and we'll confirm."),
         near=['manhattan-beach', 'hawthorne', 'playa-del-rey', 'westchester']),
    dict(slug='manhattan-beach', name='Manhattan Beach', kind='far', img='event',
         lead="Halal smash burgers cooked at your Manhattan Beach party. $20 per person for a double burger, fries and a drink.",
         h2='Manhattan Beach, the backyard burger',
         paras=["Manhattan Beach has the pier, the Strand and plenty of backyard celebrations. WAX sets up the tent and griddle and smashes every burger to order for your guests.",
                "Birthdays, graduations, school fundraisers and weddings all work. Loaded fries can replace the burger on request."],
         faq=('Can loaded fries replace the burger?', "Yes, on request. Loaded fries are fries under a smashed patty, cheese, grilled onions and sauce."),
         near=['hermosa-beach', 'el-segundo', 'redondo-beach', 'lawndale']),
    dict(slug='hermosa-beach', name='Hermosa Beach', kind='far', img='jalapeno',
         lead="Halal smash burger catering for Hermosa Beach parties and events. $20 per person, cooked on site.",
         h2='Hermosa Beach, the party burger',
         paras=["Hermosa Beach loves a good party, from Pier Plaza to the backyard. WAX brings a full burger stand to yours: tent, griddle and crew.",
                "Every guest gets a halal double smash burger, fries and a drink, cooked when they order, not hours before."],
         faq=('Is the food made ahead?', "No. We cook on our griddle at your event, and each burger is made to order."),
         near=['manhattan-beach', 'redondo-beach', 'torrance', 'el-segundo']),
    dict(slug='redondo-beach', name='Redondo Beach', kind='far', img='bacon',
         lead="Halal smash burgers cooked live at your Redondo Beach event. $20 per person.",
         h2='Redondo Beach, cooked at your event',
         paras=["Redondo Beach has the pier, King Harbor and a calendar full of school and family events. WAX catering brings the burger stand to you.",
                "Each guest gets a halal double smash burger, fries and a drink, smashed to order on our griddle."],
         faq=('What does WAX catering include?', "A double smash burger, french fries and a drink for every guest, cooked to order by our crew. We bring the tent and griddle."),
         near=['hermosa-beach', 'torrance', 'lawndale', 'manhattan-beach']),
    dict(slug='torrance', name='Torrance', kind='far', img='line',
         lead="Halal burger catering for Torrance weddings, offices and school events. $20 per person, cooked to order.",
         h2='Torrance, one burger for every event',
         paras=["Torrance is big enough for every kind of event: school carnivals, graduations, company gatherings near Del Amo and weddings across the city. A hot smash burger fits all of them.",
                "WAX brings the tent, griddle and crew. Every guest gets a halal double smash burger, fries and a drink."],
         faq=('Do you cater school events in Torrance?', "Yes. Carnivals, graduations and fundraisers all work. WAX Smash Burgers has a 100 guest catering minimum during booth hours. At all other times, the minimum is 50 guests."),
         near=['redondo-beach', 'gardena', 'lomita', 'lawndale']),
    dict(slug='gardena', name='Gardena', kind='far', img='cheese',
         lead="Halal smash burgers cooked live at your Gardena event. $20 per person for a double burger, fries and a drink.",
         h2='Gardena, a burger stand at your event',
         paras=["Gardena is a city of families, small businesses and great food. For your next party, school event or company lunch, WAX brings the whole burger stand.",
                "Every guest gets a halal double smash burger, fries and a drink, cooked to order."],
         faq=('Do you cater on weekends?', "Yes. Booth hours are Tuesday through Saturday evenings, and during those hours WAX Smash Burgers has a 100 guest catering minimum. On Sundays and Mondays, the minimum is 50 guests."),
         near=['torrance', 'hawthorne', 'lawndale', 'inglewood']),
    dict(slug='lomita', name='Lomita', kind='far', img='event',
         lead="Halal smash burger catering for Lomita parties and community events. $20 per person.",
         h2='Lomita, a small city with big parties',
         paras=["Lomita is a small city between Torrance and the Palos Verdes hills, known for backyard gatherings and community events. WAX brings the tent and griddle and cooks for every guest.",
                "Each guest gets a halal double smash burger, fries and a drink. Vegetarian and loaded fries options are available on request."],
         faq=('Is there a minimum?', "WAX Smash Burgers catering has a 100 guest minimum during booth hours (Tuesday and Wednesday 5 to 11 PM, Thursday through Saturday 5 PM to midnight). At all other times, the minimum is 50 guests."),
         near=['torrance', 'san-pedro', 'wilmington', 'gardena']),
    dict(slug='wilmington', name='Wilmington', kind='far', img='patty',
         lead="Halal burger catering for Wilmington events, crews and families. $20 per person, cooked to order.",
         h2='Wilmington, feed the whole crew',
         paras=["Wilmington works hard, with the port next door and big family celebrations at home. WAX catering serves both: crew lunches and backyard parties.",
                "We bring the tent, griddle and crew, and every guest gets a halal double smash burger, fries and a drink."],
         faq=('Can you cater a crew lunch near the port?', "Yes. Weekday lunches are outside our booth hours, so smaller crews can ask. Tell us the site, the headcount and the serving window."),
         near=['san-pedro', 'long-beach', 'lomita', 'torrance']),
    dict(slug='san-pedro', name='San Pedro', kind='far', img='tent',
         lead="Halal smash burgers cooked live at your San Pedro event. $20 per person for a double burger, fries and a drink.",
         h2='San Pedro, the burger comes to you',
         paras=["San Pedro has the Port of LA, Cabrillo Beach and Point Fermin, and a strong community calendar. WAX brings the burger stand to your party, church or school event.",
                "Every guest gets a halal double smash burger, fries and a drink, smashed to order."],
         faq=('Can you cater a church or school event in San Pedro?', "Yes. We need a spot for the tent and griddle, like a lot, courtyard or field. Tell us about the space and the headcount in your request."),
         near=['wilmington', 'lomita', 'long-beach', 'torrance']),
    dict(slug='long-beach', name='Long Beach', kind='far', img='event',
         lead="Halal smash burger catering for Long Beach weddings, offices and events. $20 per person, cooked to order.",
         h2='Long Beach, cooked live',
         paras=["Long Beach has the waterfront, the convention center, Cal State Long Beach and neighborhoods full of celebrations. WAX catering brings the tent and griddle to your event.",
                "Every guest gets a halal double smash burger, fries and a drink, cooked when they order. It's a good fit for Eid gatherings, weddings and company events."],
         faq=('Do you cater Eid gatherings in Long Beach?', "Yes. WAX Smash Burgers is a halal smash burger stand, and we cater Eid parties, masjid events and community gatherings. See our Eid catering page for details."),
         near=['wilmington', 'san-pedro', 'torrance', 'gardena']),
    dict(slug='hollywood', name='Hollywood', kind='far', img='line',
         lead="Halal smash burgers cooked live at your Hollywood event. $20 per person for a double burger, fries and a drink.",
         h2='Hollywood, the burger stand on set',
         paras=["Hollywood runs on studios, wrap parties and late nights. WAX brings the tent and griddle to your production, office or party and smashes every burger to order.",
                "Every guest gets a halal double smash burger, fries and a drink. Vegetarian guests can have a veggie or Beyond Meat burger instead."],
         faq=('Do you cater film shoots and wrap parties?', "Yes. Tell us the location, the headcount and the serving window. Weekday daytime shoots fall outside our booth hours, so smaller crews can ask."),
         near=['downtown-la', 'beverly-hills', 'east-la', 'century-city']),
    dict(slug='downtown-la', name='Downtown LA', kind='far', img='event',
         lead="Halal burger catering for Downtown LA offices, lofts and events. $20 per person, cooked to order.",
         h2='Downtown LA, lunch for the whole floor',
         paras=["Downtown LA has office towers, the Arts District and a busy event calendar around the Crypto.com Arena and the convention center. WAX catering brings a full burger stand to your lot, rooftop or courtyard.",
                "We bring the tent, griddle and crew. Every guest gets a halal double smash burger, fries and a drink, cooked when they order."],
         faq=('Can you cater a company event in a Downtown LA building?', "Often, yes. We need space for a tent and griddle, like a parking lot, plaza or rooftop that allows cooking. Check with building management and tell us what they allow."),
         near=['east-la', 'hollywood', 'beverly-hills', 'culver-city']),
    dict(slug='east-la', name='East LA', kind='far', img='cheese',
         lead="Halal smash burgers cooked live at your East LA party. $20 per person for a double burger, fries and a drink.",
         h2='East LA, the party comes with burgers',
         paras=["East LA is a community of big families and bigger celebrations: birthdays, graduations, quinceañeras and church events. WAX brings the tent and griddle so the host can enjoy the party.",
                "Every guest gets a halal double smash burger, fries and a drink, smashed to order. Loaded fries can replace the burger on request."],
         faq=('Do you cater quinceañeras and graduation parties?', "Yes. WAX Smash Burgers has a 100 guest catering minimum during booth hours. On Sundays, Mondays and before 5 PM, the minimum is 50 guests."),
         near=['downtown-la', 'hollywood', 'long-beach', 'inglewood']),
]
BY = {a['slug']: a for a in AREAS}
NEAR = [a for a in AREAS if a['kind'] == 'near']
FAR = [a for a in AREAS if a['kind'] == 'far']

def read(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return f.read()

def write(p, s):
    full = os.path.join(ROOT, p)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'w', encoding='utf-8') as f:
        f.write(s)

# ---- footer link on every page ----
def add_footer_link():
    for dirpath, _, files in os.walk(ROOT):
        for fn in files:
            if not fn.endswith('.html'):
                continue
            p = os.path.join(dirpath, fn)
            s = open(p, encoding='utf-8').read()
            s2 = s
            if 'smash-burgers/">Areas we serve</a>' not in s2:
                s2 = re.sub(r'(<footer.*?<li><a href="([./]*)locations/">Locations</a></li>)',
                            lambda m: m.group(1) + f'<li><a href="{m.group(2)}smash-burgers/">Areas we serve</a></li>', s2, count=1, flags=re.S)
            if 'halal-burgers-los-angeles/">Halal burgers in LA</a>' not in s2:
                s2 = re.sub(r'(<footer.*?<li><a href="([./]*)smash-burgers/">Areas we serve</a></li>)',
                            lambda m: m.group(1) + f'<li><a href="{m.group(2)}best-smash-burgers-los-angeles/">Best smash burgers in LA</a></li><li><a href="{m.group(2)}halal-burgers-los-angeles/">Halal burgers in LA</a></li>', s2, count=1, flags=re.S)
            if s2 != s:
                open(p, 'w', encoding='utf-8').write(s2)

add_footer_link()

# ---- template parts from find-us ----
T = read('find-us/index.html')
GTM_HEAD = T[T.index('<!-- Google Tag Manager -->'):T.index('<title>')]
GTM_BODY = T[T.index('<!-- Google Tag Manager (noscript) -->'):T.index('<header')]
HEADER = re.sub(r' aria-current="page"', '', T[T.index('<header'):T.index('</header>') + 9])
DRIP = T[T.index('<svg class="drip"'):T.index('</svg>', T.index('<svg class="drip"')) + 6]
TAIL = T[T.index('</main>') + 7:T.index('<script src="../js/forms.js')]
FORMS_JS = re.search(r'<script src="\.\./js/forms\.js\?v=[^"]*"></script>', T).group(0)
CSS = re.search(r'<link rel="stylesheet" href="\.\./css/wax\.css[^"]*">', T).group(0)
BIZ = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', T, re.S).group(1))
BIZ['@id'] = SITE + '/#business'

def rebase(s, depth):
    return s.replace('../', '../' * depth)

def esc(s):
    return html.escape(s, quote=True)

def img(key, P, cls='photo onions'):
    base, widths, w, h, alt, style = IMG[key]
    srcset = ', '.join(f'{P}img/{base}-{x}.webp {x}w' for x in widths)
    st = f' style="{style}"' if style else ''
    return (f'<img class="{cls}" src="{P}img/{base}-{widths[-1]}.webp" srcset="{srcset}" '
            f'sizes="(max-width:820px) 100vw, 660px" alt="{esc(alt)}" loading="lazy"{st} width="{w}" height="{h}">')

def faq_html(items):
    return ''.join(f'<div><dt>{esc(q)}</dt><dd class="soft">{a}</dd></div>' for q, a in items)

def strip_tags(s):
    return html.unescape(re.sub(r'<[^>]+>', '', s))

def page(path, title, desc, body, crumbs, faqs=(), extra_ld=(), scripts=''):
    depth = path.count('/')
    P = '../' * depth
    url = f'{SITE}/{path}'
    graph = [BIZ, {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + '/' + u} for i, (n, u) in enumerate(crumbs)]}]
    if faqs:
        graph.append({'@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': strip_tags(a)}} for q, a in faqs]})
    graph += list(extra_ld)
    ld = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False)
    out = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
{GTM_HEAD}<title>{esc(title)}</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/img/share.jpg">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{ld}</script>
<link rel="icon" href="{P}img/icon-180.png"><link rel="apple-touch-icon" href="{P}img/icon-180.png">
<link rel="preload" href="{P}fonts/AlfaSlabOne-Regular.woff2" as="font" type="font/woff2" crossorigin>
{rebase(CSS, depth)}
</head>
<body class="wax" id="top">
{GTM_BODY}{rebase(HEADER, depth)}<main>{body}</main>{rebase(TAIL, depth)}
{scripts}{rebase(FORMS_JS, depth)}
</body>
</html>
'''
    write(path + 'index.html', out)

def hero(h1, lead, acts):
    return (f'<section class="on-maroon"><div class="wrap plain"><h1 class="h1"><span class="brand">WAX Smash Burgers<span class="vh">: </span></span>{esc(h1)}</h1>'
            f'<p class="lead">{esc(lead)}</p><div class="acts" style="margin-top:var(--space-4)">{acts}</div></div></section>')

def stand_section(P, h2='The stand', shade=True):
    hours = ''.join(f'<div><dt>{d}</dt><dd>{t}</dd></div>' for d, t in HOURS)
    return (f'<section class="sec{" shade" if shade else ""}"><div class="wrap duo"><div><h2 class="h2">{h2}</h2>'
            f'<address style="margin:var(--space-3) 0 var(--space-4)">11321 National Blvd<br>Los Angeles, CA 90064<br><span class="soft">Corner of National and Sawtelle</span></address>'
            f'<p style="margin-bottom:var(--space-4)">WAX Smash Burgers is open Tuesday through Saturday from 5 PM, and closed Sunday and Monday.</p>'
            f'<div class="acts"><a class="btn" data-directions href="{MAPS}">Get directions</a><a class="btn ghost" href="{P}locations/">Hours and parking</a></div></div>'
            f'<dl class="hours">{hours}</dl></div></section>')

def menu_section(P, shade=False):
    items = ''.join(f'<div><dt>{n}</dt><dd class="soft">{d}</dd></div>' for n, d in MENU)
    return (f'<section class="sec{" shade" if shade else ""}"><div class="wrap duo"><div><h2 class="h2">What to order</h2>'
            f'<p class="lead" style="margin:var(--space-3) 0 var(--space-4)">{BURGER}</p><a class="btn ghost" href="{P}menu/">Full menu</a></div>'
            f'<div><dl class="plan">{items}</dl></div></div></section>')

def package_section(P, shade=True, title='$20 per person'):
    return (f'<section class="sec{" shade" if shade else ""}"><div class="wrap duo"><div><h2 class="h2">{title}</h2>'
            f'<p class="lead" style="margin-top:var(--space-3)">One package, the same for every guest.</p></div><div><dl class="plan">'
            f'<div><dt>Double smash burger</dt><dd class="soft">Two halal beef patties, American cheese, WAX sauce, pickles, grilled onions and lettuce.</dd></div>'
            f'<div><dt>French fries</dt></div><div><dt>A drink</dt><dd class="soft">A variety of soft drinks and water.</dd></div>'
            f'<div><dt>Vegetarian options</dt><dd class="soft">In place of the beef burger: a veggie burger or a Beyond Meat smash burger.</dd></div>'
            f'<div><dt>Loaded fries</dt><dd class="soft">On request, in place of the smash burger.</dd></div></dl>'
            f'<p style="margin:var(--space-4) 0">WAX Smash Burgers catering has a 100 guest minimum during booth hours. At all other times, the minimum is 50 guests. {TRAVEL}</p>'
            f'<a class="btn" href="{P}catering/#quote">Get a catering quote</a></div></div></section>')

def links_section(P, slugs, h2='Nearby', shade=True, extra=''):
    lis = ''.join(f'<li><a href="{P}smash-burgers/{s}/">{esc(BY[s]["name"])}</a><span class="soft">{"Halal smash burgers near " if BY[s]["kind"] == "near" else "Halal burger catering in "}{esc(BY[s]["name"])}</span></li>' for s in slugs)
    return (f'<section class="sec{" shade" if shade else ""}"><div class="wrap"><h2 class="h2">{h2}</h2><ul class="links">{lis}</ul>'
            f'<p style="margin-top:var(--space-5)"><a href="{P}smash-burgers/">Every area we serve</a>{extra}</p></div></section>')

def cta_section(P, shade=False):
    return (f'<section class="sec{" shade" if shade else ""}"><div class="wrap duo mid"><div><h2 class="h2">Want us to cater your next party?</h2>'
            f'<p class="lead" style="margin:var(--space-3) 0 var(--space-4)">We bring the tent, griddle and crew, and cook every burger to order at your event. $20 per person.</p>'
            f'<a class="btn" href="{P}catering/#quote">Request catering</a></div><div>{img("event", P)}</div></div></section>')

def why_section(P):
    pts = [('Halal', "Halal beef and beef bacon. There's no pork on the menu."),
           ('Open late', 'WAX Smash Burgers is open until 11 PM Tuesday and Wednesday, and until midnight Thursday through Saturday.'),
           ('$20 catering', f'A double smash burger, fries and a drink for every guest, cooked at your event. <a href="{P}catering/">Catering</a>')]
    items = ''.join(f'<div><dt>{t}</dt><dd class="soft">{d}</dd></div>' for t, d in pts)
    return (f'<section class="sec shade"><div class="wrap duo"><div><h2 class="h2">Why WAX</h2></div>'
            f'<div><dl class="plan">{items}</dl></div></div></section>')

def faq_section(faqs, shade=False, h2='Good to know'):
    return f'<section class="sec{" shade" if shade else ""}"><div class="wrap faq"><h2 class="h2">{h2}</h2><dl>{faq_html(faqs)}</dl></div></section>'

HALAL_A = 'Yes. WAX Smash Burgers is a halal smash burger stand. The beef is halal, and the bacon is beef bacon. There\'s no pork on the menu.'

# ---- area pages ----
for a in AREAS:
    path = f'smash-burgers/{a["slug"]}/'
    P = '../../'
    name = a['name']
    paras_html = ''.join('<p style="margin-bottom:var(--space-3)">' + esc(p) + '</p>' for p in a['paras'] + a.get('more', []))
    intro = (f'<section class="sec" style="padding-top:var(--space-7)"><div class="wrap duo"><div><h2 class="h2">{esc(a["h2"])}</h2></div>'
             f'<div>{paras_html}<div style="margin-top:var(--space-4)">{img(a["img"], P)}</div></div></div></section>')
    service = {'@type': 'Service', 'name': f'Halal smash burger catering in {name}', 'serviceType': 'Catering',
               'provider': {'@id': BIZ['@id']}, 'areaServed': {'@type': 'Place', 'name': f'{name}, CA'},
               'offers': {'@type': 'Offer', 'price': '20.00', 'priceCurrency': 'USD', 'description': 'Per guest: one double smash burger, french fries and one drink, cooked to order at the event.'}}
    if a['kind'] == 'near':
        prep = a.get('prep', 'near')
        title = f'Best Halal Smash Burgers {prep} {name} | WAX Smash Burgers'
        desc = f'Halal smash burgers cooked to order, a short drive from {name}. National and Sawtelle in West LA, open until midnight Thursday to Saturday.'
        faqs = [a['faq']] + a.get('faqs_more', []) + [
                (f'Where is the closest WAX Smash Burgers to {name}?', f'Our stand is at 11321 National Blvd, Los Angeles, CA 90064, at the corner of Sawtelle. We\'re open {HOURS_LINE}.'),
                ('Is WAX Smash Burgers halal?', HALAL_A),
                (f'Do you cater in {name}?', f'Yes. WAX Smash Burgers catering is $20 per person for a double smash burger, fries and a drink, cooked at your event. 100 guest minimum during booth hours and 50 guests at other times. See <a href="{P}catering/">catering</a>.')]
        seen, uniq = set(), []
        for q, ans in faqs:
            if q not in seen:
                seen.add(q); uniq.append((q, ans))
        faqs = uniq
        body = (hero(f'The best halal smash burgers {prep} {name}', a['lead'],
                     f'<a class="btn" data-directions href="{MAPS}">Get directions</a><a class="btn ghost" href="{P}menu/">See the menu</a>')
                + DRIP + intro + why_section(P) + stand_section(P, shade=False) + menu_section(P, shade=True) + faq_section(faqs)
                + links_section(P, a['near'], shade=True) + cta_section(P))
    else:
        title = f'Halal Burger Catering in {name} | WAX Smash Burgers'
        desc = f'Halal smash burger catering in {name}. $20 per person for a double burger, fries and a drink, cooked to order at your event by the WAX Smash Burgers crew.'
        faqs = [a['faq'],
                (f'How much does catering in {name} cost?', f'WAX Smash Burgers catering is $20 per person. That covers a double smash burger, fries and a drink for each guest. {TRAVEL}'),
                ('Is WAX Smash Burgers halal?', HALAL_A),
                ('Is there a minimum?', 'Yes. WAX Smash Burgers catering has a 100 guest minimum when the event is during booth hours: Tuesday and Wednesday 5 to 11 PM, Thursday through Saturday 5 PM to midnight. At all other times, the minimum is 50 guests.')]
        seen, uniq = set(), []
        for q, ans in faqs:
            if q not in seen:
                seen.add(q); uniq.append((q, ans))
        faqs = uniq
        body = (hero(f'Halal smash burger catering in {name}', a['lead'],
                     f'<a class="btn" href="{P}catering/#quote">Get a catering quote</a><a class="btn ghost" href="{TEL}">Call {PHONE}</a>')
                + DRIP + intro + package_section(P) + faq_section(faqs)
                + stand_section(P, h2='Or visit the stand') + links_section(P, a['near'], shade=False))
    page(path, title, desc, body,
         [('Home', ''), ('Areas we serve', 'smash-burgers/'), (name, path)], faqs, [service])

# ---- hub ----
P = '../'
def area_list(group):
    return ''.join(f'<li><a href="{a["slug"]}/">{esc(a["name"])}</a><span class="soft">{esc(a["h2"])}</span></li>' for a in group)
hub = (hero('Halal smash burgers across West LA and the South Bay',
            'One stand at National and Sawtelle, and a catering crew that comes to you. Find your neighborhood.',
            f'<a class="btn" data-directions href="{MAPS}">Get directions</a><a class="btn ghost" href="{P}catering/">Catering</a>')
       + DRIP
       + f'<section class="sec" style="padding-top:var(--space-7)"><div class="wrap"><h2 class="h2">Near the stand</h2><p class="lead" style="margin-top:var(--space-3)">A short drive to National and Sawtelle, and we cater here too.</p><ul class="links">{area_list(NEAR)}</ul></div></section>'
       + f'<section class="sec shade"><div class="wrap"><h2 class="h2">South Bay and beyond</h2><p class="lead" style="margin-top:var(--space-3)">We bring the tent, griddle and crew to your event. {esc(TRAVEL)}</p><ul class="links">{area_list(FAR)}</ul></div></section>'
       + f'<section class="sec"><div class="wrap"><h2 class="h2">More about WAX</h2><ul class="links"><li><a href="{P}best-smash-burgers-los-angeles/">Best smash burgers in LA</a><span class="soft">Rated 5.0 on Google.</span></li><li><a href="{P}halal-burgers-los-angeles/">Halal burgers in Los Angeles</a><span class="soft">Halal beef, no pork on the menu.</span></li><li><a href="{P}catering/eid/">Eid catering</a><span class="soft">Halal burgers at the masjid, the park or home.</span></li></ul></div></section>'
       + cta_section(P, shade=True))
page('smash-burgers/', 'Areas We Serve: West LA and South Bay | WAX Smash Burgers',
     'Halal smash burgers near Sawtelle, Palms, Mar Vista, Culver City, Santa Monica and more, plus burger catering across the South Bay. WAX Smash Burgers, National and Sawtelle.',
     hub, [('Home', ''), ('Areas we serve', 'smash-burgers/')])

# ---- best smash burgers in LA ----
best_faqs = [
    ('Where can I get the best smash burger in LA?', 'We think it\'s at WAX: halal beef smashed to order on a hot griddle at National and Sawtelle in West LA, rated 5.0 on Google. Come judge for yourself, Tuesday through Saturday from 5 PM.'),
    ('What makes a smash burger different?', 'The patty is pressed thin onto very hot steel, so the edges turn brown and crisp while the middle stays juicy. It\'s cooked in a couple of minutes, right when you order.'),
    ('What should I order first?', 'The WAX Double: two smashed patties, American cheese, WAX sauce, pickles, grilled onions and lettuce. $11, or $15 as a combo with fries and a drink.'),
    ('Is WAX Smash Burgers halal?', HALAL_A),
]
best = (hero('The best smash burgers in LA', 'Halal beef, smashed to order on a hot griddle at National and Sawtelle. Rated 5.0 on Google.',
             f'<a class="btn" data-directions href="{MAPS}">Get directions</a><a class="btn ghost" href="{P}menu/">See the menu</a>')
        + DRIP
        + '<section class="wrap proof" aria-label="Reviews" data-reviews><p><strong>5.0 on Google</strong>168 reviews</p>\n<blockquote>“Best burgers I ever tried!”<cite>Customer story on Instagram</cite></blockquote><blockquote>“Sooooo bomb!”<cite>Customer story on Instagram</cite></blockquote></section>'
        + f'<section class="sec shade"><div class="wrap duo"><div><h2 class="h2">What makes it the best</h2></div><div>'
          '<p style="margin-bottom:var(--space-3)">A great smash burger comes down to a few things done right. The beef goes onto a very hot steel griddle and gets pressed thin, so the edges turn brown and crisp. American cheese melts over it in seconds. Then it goes on a toasted bun with WAX sauce, pickles, grilled onions and lettuce.</p>'
          '<p>Nothing is cooked ahead. Every burger is smashed when you order it, and the beef is halal.</p>'
          f'<div style="margin-top:var(--space-4)">{img("patty", P)}</div></div></div></section>'
        + menu_section(P) + stand_section(P) + faq_section(best_faqs)
        + links_section(P, ['sawtelle', 'palms', 'mar-vista', 'culver-city', 'santa-monica', 'westwood'], h2='Close to the stand', shade=True)
        + cta_section(P))
page('best-smash-burgers-los-angeles/', 'Best Smash Burgers in LA: Halal, Rated 5.0 | WAX Smash Burgers',
     'Looking for the best smash burger in LA? WAX smashes halal beef to order at National and Sawtelle in West LA, rated 5.0 on Google. Open Tue to Sat from 5 PM.',
     best, [('Home', ''), ('Best smash burgers in LA', 'best-smash-burgers-los-angeles/')], best_faqs,
     scripts=f'<script src="{P}js/reviews.js" defer></script>\n')

# ---- halal burgers in LA ----
halal_faqs = [
    ('Is WAX Smash Burgers halal?', HALAL_A),
    ('Is the bacon halal?', 'Yes. It\'s beef bacon, $2 on any burger.'),
    ('Do you cater Eid and masjid events?', f'Yes. WAX Smash Burgers catering is $20 per person for a double smash burger, fries and a drink, cooked at your event. See <a href="{P}catering/eid/">Eid catering</a>.'),
    ('Where is WAX?', f'11321 National Blvd, Los Angeles, CA 90064, at the corner of Sawtelle in West LA. Open {HOURS_LINE}.'),
]
halal = (hero('Halal smash burgers in Los Angeles', 'Halal beef, smashed to order at National and Sawtelle in West LA. No pork on the menu.',
              f'<a class="btn" data-directions href="{MAPS}">Get directions</a><a class="btn ghost" href="{P}menu/">See the menu</a>')
         + DRIP
         + f'<section class="sec" style="padding-top:var(--space-7)"><div class="wrap duo"><div><h2 class="h2">Halal, and smashed to order</h2></div><div>'
           '<p style="margin-bottom:var(--space-3)">Finding a halal burger in LA that\'s actually great shouldn\'t be hard. WAX is a halal smash burger stand: the patties are halal beef, the bacon is beef bacon, and there\'s no pork on the menu.</p>'
           '<p>Every burger is pressed thin on a hot griddle when you order it, so the edges come out crisp and the cheese melts right in. Bring the family, bring friends, and order a round of doubles.</p>'
           f'<div style="margin-top:var(--space-4)">{img("bacon", P)}</div></div></div></section>'
         + menu_section(P, shade=True)
         + f'<section class="sec"><div class="wrap duo mid"><div><h2 class="h2">Halal catering</h2><p class="lead" style="margin:var(--space-3) 0 var(--space-4)">Eid parties, masjid fundraisers, weddings and family gatherings. $20 per person for a halal double smash burger, fries and a drink, cooked at your event.</p><div class="acts"><a class="btn" href="{P}catering/#quote">Get a catering quote</a><a class="btn ghost" href="{P}catering/eid/">Eid catering</a></div></div><div>{img("event", P)}</div></div></section>'
         + stand_section(P) + faq_section(halal_faqs)
         + links_section(P, ['west-la', 'culver-city', 'santa-monica', 'inglewood', 'torrance', 'long-beach'], h2='Halal burgers near you', shade=True))
page('halal-burgers-los-angeles/', 'Halal Burgers in Los Angeles | WAX Smash Burgers',
     'Halal smash burgers in Los Angeles: halal beef, beef bacon and no pork on the menu. WAX is at National and Sawtelle in West LA. Halal catering for Eid and events.',
     halal, [('Home', ''), ('Halal burgers in Los Angeles', 'halal-burgers-los-angeles/')], halal_faqs)

# ---- locations ----
P = '../'
DIST = {'sawtelle': 'On the same street, about 1 mile south of Sawtelle Japantown',
        'west-la': 'The stand is in West LA, at National and Sawtelle',
        'palms': 'About 1.5 miles west along National Blvd',
        'mar-vista': 'About 2 miles north', 'culver-city': 'About 2 miles northwest of downtown Culver City',
        'century-city': 'About 2 miles southwest', 'westwood': 'About 2.5 miles south of Westwood Village',
        'brentwood': 'About 3 miles south', 'beverly-hills': 'About 3.5 miles southwest',
        'venice': 'About 3.5 miles northeast', 'playa-vista': 'About 4 miles north',
        'marina-del-rey': 'About 4 miles north', 'santa-monica': 'About 4 miles east of downtown Santa Monica',
        'fox-hills': 'About 4 miles northwest', 'westchester': 'About 5 miles north',
        'playa-del-rey': 'About 5 miles north'}
loc_near = ''.join(f'<li><a href="{P}smash-burgers/{a["slug"]}/">{esc(a["name"])}</a><span class="soft">{esc(DIST[a["slug"]])}.</span></li>' for a in NEAR)
loc_far = ''.join(f'<li><a href="{P}smash-burgers/{a["slug"]}/">{esc(a["name"])}</a><span class="soft">Halal burger catering in {esc(a["name"])}</span></li>' for a in FAR)
loc_faqs = [
    ('Where can I get a smash burger in West LA?', f'At WAX Smash Burgers, 11321 National Blvd on the corner of Sawtelle in West LA. WAX Smash Burgers smashes halal beef to order and is open {HOURS_LINE}.'),
    ('Where can I get cheap, good burgers in West LA?', 'At WAX Smash Burgers, National and Sawtelle. A WAX Single is $8 and a WAX Double is $11, and fries and a drink add $4. Every burger is halal beef, smashed to order.'),
    ('Is there a smash burger stand near the 405 and the 10?', 'Yes. WAX Smash Burgers is a smash burger stand at National Blvd and Sawtelle in West LA, right by where the 405 and the 10 meet. Look for the maroon tent from 5 PM, Tuesday through Saturday.'),
    ('Where can I get a burger near UCLA?', 'At WAX Smash Burgers, a smash burger stand about 2.5 miles south of Westwood Village at National and Sawtelle. Halal beef, smashed to order, open until midnight Thursday through Saturday.'),
    ('How many locations does WAX Smash Burgers have?', 'WAX Smash Burgers has one stand, at 11321 National Blvd, Los Angeles, CA 90064. WAX Smash Burgers catering also comes to events across Los Angeles.'),
    ('Is there a WAX Smash Burgers near Santa Monica?', 'Yes. The WAX Smash Burgers stand is about 4 miles east of downtown Santa Monica, at National and Sawtelle in West LA.'),
    ('Is there a WAX Smash Burgers near Culver City?', 'Yes. The WAX Smash Burgers stand is about 2 miles northwest of downtown Culver City, at National and Sawtelle.'),
    ('Is there a WAX Smash Burgers near Brentwood?', 'Yes. The WAX Smash Burgers stand is about 3 miles south of Brentwood, at National and Sawtelle in West LA.'),
    ('Is WAX Smash Burgers open on Sunday?', 'No. WAX Smash Burgers is closed on Sunday and Monday. Sundays and Mondays are open for catering.'),
    ('Where do I park?', 'Most guests park on the nearby streets around National and Sawtelle. Check the posted signs, since rules change from block to block.'),
    ('How much does WAX Smash Burgers catering cost?', f'WAX Smash Burgers catering is $20 per person for a double smash burger, fries and a drink, cooked at your event. {TRAVEL}'),
    ('How far ahead should I book catering?', 'As early as you can, since dates fill up. Send WAX Smash Burgers your date, time, city and headcount, and we\'ll confirm.'),
    ('Is WAX Smash Burgers well reviewed?', 'WAX Smash Burgers is rated 5.0 on Google.'),
]
locs = (hero('Locations', 'WAX Smash Burgers has one stand, at 11321 National Blvd on the corner of Sawtelle in West LA. Our catering crew covers the rest of Los Angeles.',
             f'<a class="btn" data-directions href="{MAPS}">Get directions</a><a class="btn ghost" href="{P}catering/">Catering</a>')
        + DRIP
        + stand_section(P, h2='West LA: National and Sawtelle', shade=False).replace(f'<a class="btn ghost" href="{P}locations/">Hours and parking</a>', '')
        + menu_section(P, shade=True)
        + f'<section class="sec"><div class="wrap"><h2 class="h2">Close to the stand</h2><p class="lead" style="margin-top:var(--space-3)">WAX Smash Burgers is a short drive from these neighborhoods. Distances are approximate.</p><ul class="links">{loc_near}</ul></div></section>'
        + f'<section class="sec shade"><div class="wrap"><h2 class="h2">Catering across LA</h2><p class="lead" style="margin-top:var(--space-3)">WAX Smash Burgers brings the tent, griddle and crew to events in every neighborhood above, and to these cities too.</p><ul class="links">{loc_far}</ul></div></section>'
        + package_section(P, shade=False, title='Catering: $20 per person')
        + faq_section(loc_faqs, shade=True))
page('locations/', 'WAX Smash Burgers Locations: West LA Stand and Catering Area',
     'One WAX Smash Burgers stand at National and Sawtelle in West LA, minutes from Santa Monica, Culver City and Brentwood. Catering across LA, $20 per person.',
     locs, [('Home', ''), ('Locations', 'locations/')], loc_faqs)

# ---- sitemap.xml ----
urls = ['', 'menu/', 'catering/', 'catering/weddings/', 'catering/corporate/', 'catering/eid/', 'locations/', 'gallery/',
        'best-smash-burgers-los-angeles/', 'halal-burgers-los-angeles/', 'smash-burgers/'] + [f'smash-burgers/{a["slug"]}/' for a in AREAS]
write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
      + ''.join(f'  <url><loc>{SITE}/{u}</loc><lastmod>{TODAY}</lastmod></url>\n' for u in urls) + '</urlset>\n')

# ---- llms.txt ----
menu_lines = '\n'.join(f'- {n}: {d}' for n, d in MENU)
near_lines = '\n'.join(f'- [{a["name"]}]({SITE}/smash-burgers/{a["slug"]}/): halal smash burgers near {a["name"]}, a short drive to the stand' for a in NEAR)
far_lines = '\n'.join(f'- [{a["name"]}]({SITE}/smash-burgers/{a["slug"]}/): halal burger catering in {a["name"]}' for a in FAR)
write('llms.txt', f'''# WAX Smash Burgers

> WAX Smash Burgers is a halal smash burger stand in West Los Angeles, at 11321 National Blvd (corner of Sawtelle), Los Angeles, CA 90064. Burgers are halal beef, smashed to order on a hot steel griddle, rated 5.0 on Google. WAX also caters events across Los Angeles and the South Bay for $20 per person.

## Visit the stand
- Address: 11321 National Blvd, Los Angeles, CA 90064. Corner of National Blvd and Sawtelle Blvd, West LA, near the 405 and the 10. Look for the maroon tent.
- Hours: {HOURS_LINE}. Closed Sunday and Monday.
- Phone: {PHONE}
- Instagram: https://www.instagram.com/waxsmashburgers/
- Locations, hours and directions: {SITE}/locations/

## Halal
- WAX is a halal smash burger stand. The beef is halal and the bacon is beef bacon. There is no pork on the menu.
- Halal burgers in Los Angeles: {SITE}/halal-burgers-los-angeles/

## Menu (stand prices)
{menu_lines}
- Drinks: soft drink $2 (varieties change day to day), water $2
- Every burger: {BURGER}
- Full menu: {SITE}/menu/

## Catering
- $20 per person. Each guest gets a double smash burger (two halal beef patties, American cheese, WAX sauce, pickles, grilled onions, lettuce), french fries and a drink (a variety of soft drinks and water), cooked to order at the event.
- Vegetarian guests can have a veggie burger or a Beyond Meat smash burger instead of the beef burger. Loaded fries can replace the burger on request.
- Minimum: 100 guests when the event overlaps booth hours (Tuesday and Wednesday 5 to 11 PM, Thursday through Saturday 5 PM to midnight). At all other times, the minimum is 50 guests.
- Travel: {TRAVEL}
- WAX brings the tent, griddle and crew. Nothing is cooked ahead.
- Request a quote: {SITE}/catering/#quote
- Weddings: {SITE}/catering/weddings/
- Offices and corporate: {SITE}/catering/corporate/
- Eid and community events: {SITE}/catering/eid/

## Best smash burgers in LA
- {SITE}/best-smash-burgers-los-angeles/

## Neighborhoods near the stand
{near_lines}

## South Bay and beyond (catering)
{far_lines}

## All areas
- {SITE}/smash-burgers/
''')
print(f'built {len(AREAS)} area pages, hub, best, halal, sitemap ({len(urls)} urls), llms.txt')
