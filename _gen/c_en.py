# -*- coding: utf-8 -*-
# English content for the new pages.

SERVICES = [
    ("service-design-interieur", "Interior design"),
    ("service-design-commercial", "Commercial design"),
    ("service-architecture-3d", "Architecture and 3D"),
    ("service-execution-finitions", "Execution and finishing"),
    ("service-construction-gestion", "Construction and project management"),
]

CTA = ("cta", "A project in mind?", "Send us the plans, photographs of the space, or just the idea.")

PAGES = {}

# --------------------------------------------------------------- 01 interior design
PAGES["service-design-interieur"] = dict(
    title="Interior design: plans, materials and light | SK ATELIER",
    desc="Interior design for flats, villas and houses: survey, layout plans, materials, furniture, lighting and 3D views. Studied by the studio, in Nabeul and Tunis.",
    eyebrow="Service 01",
    h1="Interior design, from use to material.",
    lead="Plans, layout, materials, furniture and light. The studio draws the interior as a whole, for a flat, a villa or a family house.",
    schema_type="InteriorDesign",
    schema_name="Interior design",
    schema_desc="Study and design of residential interiors: survey, layout plans, materials, furniture, lighting, 3D views.",
    blocks=[
        ("quality", "What the service covers", "", [
            ("Survey and diagnosis", "Measurements, orientation, daylight, the state of what exists, the constraints of the building."),
            ("Layout plans", "Circulation, zones, storage: every metre settled before anything is furnished."),
            ("Materials and colours", "Material boards, samples, colour matches, choice of finishes."),
            ("Furniture and lighting", "Selection, bespoke drawing, lighting plans and colour temperatures."),
            ("3D views", "Seeing the space before it is built, room by room."),
        ]),
        ("split", "Who it is for", "<h2>Who it is for</h2><p>Flats, villas, family houses, and single rooms taken on their own: living room, kitchen, bedroom, hall, hammam. The mission runs from drawing one room to reworking a whole home.</p><h2>What we look at first</h2><p>Use before style: who lives there, at what hours, in what light. Then the constraints: the structure, the existing services, what cannot move.</p><p>The budget is treated as part of the brief, not as bad news at the end. It steers the materials and the level of detail.</p>",
         "salon-04.jpg", "Completed · photograph",
         "Three arched mirrors with their glass globes, ivory armchair and a vase of flowers in the foreground", 969, 1212),
        ("process", "How it runs", "Four moments, with something clear at the end of each.", [
            ("First meeting and brief", "The space, its uses, the budget and what is already fixed."),
            ("Survey and study", "Measured on site, plans of what exists, first intentions."),
            ("Design and 3D", "Layout plans, material boards, 3D views."),
            ("Quote and execution", "Priced items, then the work itself if you entrust it to us."),
        ]),
        ("prose", "What you receive",
         "<ul><li>Plans of the existing space and the layout plans.</li><li>Material boards and finish references.</li><li>The furniture and lighting selection, with references.</li><li>3D views of the main spaces.</li><li>The schedule of items, ready to be priced.</li></ul><p>The set is delivered as a PDF and as plans to scale.</p>"),
        ("notice", "The study, the design, the plans and the 3D views are produced by the studio. The work is carried out by specialist trades, coordinated and checked by the studio. The exact split of the services is written in the quote."),
        CTA,
    ],
)

# --------------------------------------------------------------- 02 commercial design
PAGES["service-design-commercial"] = dict(
    title="Commercial design: restaurants, shops, offices | SK ATELIER",
    desc="Design of commercial spaces: restaurants and cafés, shops, offices, clinics. Circulation, day and night lighting, durable materials, 3D views.",
    eyebrow="Service 02",
    h1="Places that work by day and by night.",
    lead="Restaurants, cafés, shops, offices, clinics. The studio designs commercial spaces where circulation, light and upkeep matter as much as looks.",
    schema_type="InteriorDesign",
    schema_name="Commercial design",
    schema_desc="Design of commercial spaces: restaurants, cafés, shops, offices and clinics.",
    blocks=[
        ("quality", "What the service covers", "", [
            ("Study of the operation", "How the place fills, serves and cleans: the plan follows the service."),
            ("Circulation and comfort", "Entrances, flows, seating, acoustics, widths of passage."),
            ("Image and materials", "Materials that age well, the house palette, details that last."),
            ("Light by day and by night", "Two distinct scenes, with their levels and moods."),
            ("3D views", "The room, the window and the counter shown before work starts."),
        ]),
        ("split", "Who it is for", "<h2>Who it is for</h2><p>Restaurants and cafés, shops, offices and company spaces, clinics and practices. New places, and working places taken on without closing them entirely.</p><h2>What we look at first</h2><p>The customer's path, from the pavement to the table. Then what the place has to withstand: footfall, cleaning, wear, and the operating constraints of the trade.</p><p>A room is judged by its evening light as much as its midday light. We draw both.</p>",
         "concept-restaurant.jpg", "3D visual · concept, not built",
         "Restaurant room: green banquettes, marble tables and an arch towards the bar", 1600, 1067),
        ("process", "How it runs", "From the service to the material, then to the site.", [
            ("First meeting and brief", "The trade, the service, the customers, the constraints of the place."),
            ("Study and concept", "Operating plan, zones, first intentions for materials."),
            ("Design and 3D", "Plans, material boards, day and night lighting, 3D views."),
            ("Quote and execution", "Priced items, phasing, then the work."),
        ]),
        ("prose", "What you receive",
         "<ul><li>The layout plan and the operating plan.</li><li>Material boards and finish references.</li><li>Lighting plans, day and night.</li><li>3D views of the room and the window.</li><li>The schedule of items, ready to be priced.</li></ul><p>For a place in operation, the phasing of the work is discussed from the quote onwards.</p>"),
        ("notice", "The study, the design, the plans and the 3D views are produced by the studio. The work is carried out by specialist trades, coordinated and checked by the studio. The exact split of the services is written in the quote."),
        CTA,
    ],
)

# --------------------------------------------------------------- 03 architecture & 3D
PAGES["service-architecture-3d"] = dict(
    title="Architecture and 3D: plans, façades, visualisation | SK ATELIER",
    desc="Architectural design and 3D visualisation: sketch, plans, sections, façades, interior and exterior images. Villas, extensions, façades to rework.",
    eyebrow="Service 03",
    h1="Draw the building, then show it.",
    lead="Plans, sections, façades and 3D visualisations. The studio draws the volumes, arranges them, and shows them before work begins.",
    schema_type="ArchitecturalService",
    schema_name="Architecture and 3D visualisation",
    schema_desc="Architectural design and 3D visualisation: plans, sections, façades and images of the project.",
    blocks=[
        ("quality", "What the service covers", "", [
            ("Sketch and volumes", "Siting, footprints, heights, the relation to the garden and the street."),
            ("Plans and sections", "Distribution, circulation, openings, proportions of each room."),
            ("Façades and details", "Façade materials, windows and doors, balustrades, canopies."),
            ("3D visualisation", "Interior and exterior images, by day and in the evening."),
            ("Technical coordination", "Electrical, lighting and plumbing studied with the project, not after it."),
        ]),
        ("split", "Who it is for", "<h2>Who it is for</h2><p>New villas or villas to transform, extensions, façades to rework, and projects that need to be seen before they are launched.</p><h2>What we look at first</h2><p>The plot and its orientation, the light, the views, the access. Then what the place allows: the planning rules that apply are checked case by case, before drawing.</p><p>A 3D image is not a project. The project is the set of plans and the specification that goes with it.</p>",
         "proj-villa-tunis-1.jpg", "3D concept · not built",
         "Villa in Tunis at night: lit pool, curved façade and lit rooms", 1200, 900),
        ("process", "How it runs", "From the sketch to the images, then to the working drawings.", [
            ("Sketch", "Volumes, siting, first intentions."),
            ("Preliminary design", "Plans, sections, façades, choice of materials."),
            ("3D visualisation", "Interior and exterior images of the project."),
            ("Working drawings", "Details for the trades."),
        ]),
        ("prose", "What you receive",
         "<ul><li>Plans, sections and façades to scale.</li><li>The interior and exterior 3D views.</li><li>The specification of materials and works.</li><li>Working drawings, when the mission includes them.</li></ul><p>The set is delivered as a PDF and as plans to scale.</p>"),
        ("notice", "The studio produces the plans and the 3D views. Technical studies and permit applications are set out in the quote, with the parties concerned, project by project."),
        CTA,
    ],
)

# --------------------------------------------------------------- 04 execution & finishing
PAGES["service-execution-finitions"] = dict(
    title="Execution: drawings, estimated cost and supervision to handover | SK ATELIER",
    desc="Construction and structural drawings, electrical, ceilings, plumbing, tiling, joinery, doors and windows. Design and 3D, an estimated cost, then supervision through to handover.",
    eyebrow="Service 04",
    h1="From bare ground to the key in hand.",
    lead="The studio takes the project in whatever state it is in, bare ground or an existing building, and carries it to the end: design and visualisation, execution drawings, then supervision through to handover.",
    schema_type="HomeAndConstructionBusiness",
    schema_name="Execution, drawings and project supervision",
    schema_desc="Construction and structural drawings, technical packages, estimated cost and supervision through to handover.",
    blocks=[
        ("quality", "Design and visualisation", "The project is seen before it is built.", [
            ("The decor in detail", "Interior design drawn room by room, with the materials and the finishes."),
            ("3D views", "Every space shown before the work starts, by day and in the evening."),
            ("Video of the building", "The project walked through in moving images."),
        ]),
        ("prose", "The execution drawings",
         "<p>The studio produces all the drawings itself, structural drawings included. They are drawn to be executed and built, not only presented.</p>"
         "<ul>"
         "<li>Construction drawings with the layout: floor plans, 2D sections, 2D façades, and details that can be executed and built.</li>"
         "<li>Structural drawings: reinforced concrete and steel frame.</li>"
         "<li>Electrical drawings, all kinds.</li>"
         "<li>Ceiling drawings: plaster, slabs, or any other material.</li>"
         "<li>Plumbing drawings, all kinds.</li>"
         "<li>Tiling drawings, with the choice and the quantities: interior and exterior floors, façades where there are any, sanitary fittings and shower rooms.</li>"
         "<li>Panel joinery drawings, all kinds.</li>"
         "<li>Aluminium joinery drawings, all kinds, according to the requirements of the building.</li>"
         "<li>Drawings for doors and windows and the ironwork that goes with them, with contemporary designs.</li>"
         "</ul>"
         "<p>The estimated cost of the project comes with the drawings: the client knows what the whole of it costs before the work begins.</p>"),
        ("prose", "Supervision through to handover",
         "<p>The studio follows the progress of the project from its initial state, bare ground or an existing building, to the last step: the key handed to the client.</p>"
         "<ol>"
         "<li>The starting point: what the studio takes on at the outset.</li>"
         "<li>The trades: the contractors coordinated, and the order of their work.</li>"
         "<li>Checking: the site visited and verified at each stage.</li>"
         "<li>Handover: the finished space handed to the client, key in hand.</li>"
         "</ol>"
         "<p>The works covered run from the floor to the last coat: surfaces and tiling, ceilings and light, joinery and bespoke furniture, paint and finishing details.</p>"),
        ("split", "Who it is for", "<h2>Who it is for</h2><p>A new build to carry from start to finish, a heavy renovation, an existing building taken on from its original state, or a set of drawings made elsewhere that has to hold up on site.</p><h2>What we look at first</h2><p>The real state of the starting point: bare ground, structure, or a building to rework. That is what decides what can stay and what has to be redone.</p><p>A good finish is decided by junctions two millimetres wide.</p>",
         "salon-06.jpg", "Completed · photograph",
         "The curved wall lit by a cove behind the wall screen, gold clock to the right, marble floor", 1165, 874),
        ("notice", "The drawings, the 3D views and the estimated cost are established by the studio. The work is carried out by specialist trades, coordinated and checked by the studio. The exact scope of each mission is written in the quote."),
        CTA,
    ],
)

# --------------------------------------------------------------- 05 construction & management
PAGES["service-construction-gestion"] = dict(
    title="Construction and project management, general contractor | SK ATELIER",
    desc="Construction, general contracting and project management: programme, coordination of the packages, quality control and handover. One point of contact from start to finish.",
    eyebrow="Service 05",
    h1="One point of contact, from structure to handover.",
    lead="Construction, general contracting, supervision and coordination. The studio holds the programme, the order of the trades and quality control.",
    schema_type="GeneralContractor",
    schema_name="Construction and project management",
    schema_desc="Construction, general contracting, site supervision and coordination of the trades.",
    blocks=[
        ("quality", "What the service covers", "", [
            ("General contracting", "One point of contact for all the packages."),
            ("Programme", "Dated stages, deliveries, the order of the trades."),
            ("Coordination", "Electrical, plumbing, joinery, paint: the interfaces are held."),
            ("Quality control", "A site visited and checked, not merely handed over."),
            ("Handover", "A handover visit, a list of points, the rework followed up."),
        ]),
        ("split", "Who it is for", "<h2>Who it is for</h2><p>New construction, extensions, heavy renovation, and projects followed from a distance by a client who cannot be on site.</p><h2>What we look at first</h2><p>Budget and programme, taken together: a project pushed to be quick costs more, a project squeezed too tight takes longer. Then the interfaces between the packages, which is where sites slip.</p><p>Supervision is a matter of presence: visits, checks, decisions taken in time.</p>",
         "salon-03.jpg", "Completed · photograph",
         "The mirror wall: three arched mirrors in gold frames, glass globe pendants, armchairs and round tables", 1240, 930),
        ("process", "How it runs", "From the budget to the handover.", [
            ("Framing and budget", "What the project asks for, what it costs."),
            ("Quote and programme", "A quote per package, a dated programme."),
            ("Starting on site", "Set-up, order of the trades, first deliveries."),
            ("Supervision and coordination", "Visits, checks, decisions."),
            ("Handover", "A handover visit and the rework followed up."),
        ]),
        ("prose", "What you receive",
         "<ul><li>A quote per package and a dated programme.</li><li>Direction of the contractors and coordination of the interfaces.</li><li>Checking of the work at each stage.</li><li>A handover visit, with the list of points to put right.</li></ul>"),
        ("notice", "The studio directs and checks; the work is carried out by specialist contractors. The exact scope of each mission is written in the quote. For a project followed from a distance, the rhythm of the visits is fixed in the same place."),
        CTA,
    ],
)

# --------------------------------------------------------------- process
PAGES["processus"] = dict(
    title="The stages of a project, from first meeting to handover | SK ATELIER",
    desc="The ten stages of an SK ATELIER project: meeting, brief, survey, concept, 3D, technical documentation, budget, coordination, quality control and handover.",
    eyebrow="The method",
    h1="Ten stages, from the first meeting to handover.",
    lead="The same path for every project, with a scope that changes with the mission you give us.",
    schema_type=None, schema_name=None, schema_desc=None,
    blocks=[
        ("notice", "Not every stage applies to every mission. Decoration alone does not need technical documentation; new construction needs all of them. The six-stage summary on the home page is the condensed version of this page."),
        ("process", "The path", "What happens, and what you get out of it.", [
            ("First meeting", "We listen to the space, its uses, the budget and the calendar. Nothing is decided, nothing is signed."),
            ("Brief", "What you want, what you do not want, what is already fixed: written down, and read back with you."),
            ("Visit and survey", "Measurements, orientation, light, the state of what exists, technical constraints."),
            ("Study and concept", "Layout plans, intentions for materials and light. Two or three directions, then one."),
            ("Design and 3D visualisation", "The spaces are seen before they are built, by day and in the evening."),
            ("Technical documentation", "Working drawings and details for the trades, when the mission includes them."),
            ("Budget and quote", "One item per trade, with the materials: priced, dated, written."),
            ("Coordination of the work", "Trades led, programme held, interfaces checked."),
            ("Quality control", "A site visited and checked at each stage, not only at the end."),
            ("Handover", "A handover visit, the list of points, the rework followed up, the finished space handed over."),
        ]),
        ("quality", "What never changes", "Whatever the level of the mission.", [
            ("One point of contact", "The studio follows the project from start to finish, with no handover."),
            ("The budget, early", "It steers the materials and the level of detail, from the concept onwards."),
            ("The detail, decided before site", "Every junction and every profile is drawn, not improvised."),
            ("Checking", "A site is checked; it is not handed over blind."),
        ]),
        CTA,
    ],
)

# --------------------------------------------------------------- FAQ
FAQ_ITEMS = [
    ("What kind of places do you take on?",
     "<p>Flats, villas and houses, shops and restaurants, offices and clinics. The same basis of work applies to all of them: study, design, then the work itself if you entrust it to us.</p>"),
    ("Where do you work?",
     "<p>The studio is established in Nabeul and Tunis, and projects in Tunisia are visited on site. For a project in Egypt, Dubai or elsewhere, write to us with the town: we will tell you whether it can be followed from a distance, and how. The studio does not claim an office outside Tunisia.</p>"),
    ("Design only, design and build, or turnkey?",
     "<p>Three levels. Design only: plans, materials and 3D, and you build with your own tradesmen. Design and build: the studio designs, then builds with the trades it coordinates. Turnkey: from the first meeting to handover, one point of contact.</p>"),
    ("Can I build with my own tradesmen?",
     "<p>Yes. That is the design-only level. You receive a set precise enough to be executed by someone else, with the plans, the materials and the references.</p>"),
    ("How does the first meeting go?",
     "<p>A conversation, then a visit to the place when there is one. We look at what exists, we listen to the use and the budget. Nothing is committed at that stage.</p>"),
    ("What should I prepare?",
     "<p>Existing plans if there are any, photographs of the place, the measurements if you have them, and a list of what bothers you today. That is already a lot.</p>"),
    ("How long does a project take?",
     "<p>It depends on the floor area, the level of the mission and the number of trades. The calendar is fixed in the quote, stage by stage, before work begins.</p>"),
    ("What does a study cost?",
     "<p>The amount depends on the area and the extent of the mission. It is given in writing after the visit, before any commitment.</p>"),
    ("Are the 3D images the final project?",
     "<p>No. A 3D image shows an intention: volumes, materials, a light. The project is the set of plans and the specification that goes with it. An image can be beautiful and a detail impossible to build; the set of documents is what settles it.</p>"),
    ("Do you take on construction and structure?",
     "<p>Yes. The studio takes on construction and general contracting, with the specialist trades it coordinates and checks.</p>"),
    ("Do you work with partners?",
     "<p>Yes, for the work itself. The study, the design, the plans, the 3D views and the supervision are done by the studio; the building work is carried out by specialist contractors. The exact split is written in the quote, item by item.</p>"),
    ("How are the fees settled?",
     "<p>The quote sets the amount and the payment schedule, project by project, before work begins.</p>"),
    ("How do I send photographs or plans?",
     "<p>By WhatsApp or by email, as attachments. The form on this site stores nothing: it prepares a message that you send yourself, through WhatsApp or your mail app.</p>"),
    ("Can I see completed work?",
     "<p>Yes: one finished space is photographed on the site, the Grain de Beauté beauty centre in Béni Khiar. The other pages show 3D concepts, labelled as such. The studio never presents a concept as a finished space.</p>"),
]

PAGES["faq"] = dict(
    title="Frequently asked questions | SK ATELIER",
    desc="The questions asked before starting: places, areas covered, levels of service, lead times, fees, 3D images and completed work.",
    eyebrow="Frequently asked questions",
    h1="The questions we are asked before starting.",
    lead="Short answers, with no promises in the air. If yours is not here, write to us.",
    schema_type=None, schema_name=None, schema_desc=None,
    blocks=[
        ("faq", "Frequently asked questions", "", FAQ_ITEMS),
        CTA,
    ],
)
