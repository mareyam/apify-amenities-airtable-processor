# update amenties code
import requests
import googlemaps
import time

# Airtable setup
amenities_html = ""
AIRTABLE_API_KEY = "pat2WsZZK3mMRPkua.51d5ffef9db33b0b866b55870f74343ae70d132f2481f1af2de5456b5622bd50"
AIRTABLE_BASE_ID = "app79G4gcDC3l2f4g"
AIRTABLE_TABLE_ID = "tblLu03udJ2S5fptj"
AIRTABLE_INPUT_URL = f"https://api.airtable.com/v0/{AIRTABLE_BASE_ID}/{AIRTABLE_TABLE_ID}"
BASE_URL = f"https://api.airtable.com/v0/{AIRTABLE_BASE_ID}/{AIRTABLE_TABLE_ID}"
HEADERS = {
    "Authorization": f"Bearer {AIRTABLE_API_KEY}",
    "Content-Type": "application/json"
}
API_KEY = 'AIzaSyAmHIhFcHWiB-uSnY7G-uqtLi2AjqONyyM'
gmaps = googlemaps.Client(key=API_KEY)

def get_all_properties():
    """Fetch all property records from Airtable with lat/lng."""
    records = []
    offset = None
    while True:
        params = {
        "fields[]": [
            "Google Map Lat",
            "Google Map Lng",
            "Amenities Nearby",
            "Lat Lng Input"
        ]
        }
        if offset:
            params["offset"] = offset
        r = requests.get(AIRTABLE_INPUT_URL, headers=HEADERS, params=params, timeout=120)
        r.raise_for_status()
        data = r.json()
        for rec in data.get("records", []):
            fields = rec.get("fields", {})
            lat = fields.get("Google Map Lat")
            lng = fields.get("Google Map Lng")
            lat_lng_input = fields.get("Lat Lng Input", "")

            if lat is not None and lng is not None:
                records.append({"id": rec["id"], "Google Map Lat": lat, "Google Map Lng": lng, "Lat Lng Input":lat_lng_input})
        offset = data.get("offset")
        if not offset:
            break
    return records

def update_amenities_in_airtable(record_id, amenities_html):
    """Patch the Amenities Nearby field for a record in Airtable."""
    url = f"{AIRTABLE_INPUT_URL}/{record_id}"
    data = {"fields": {"Amenities Nearby": amenities_html}}
    try:
        response = requests.patch(url, headers=HEADERS, json=data, timeout=120)
        if response.status_code in [200, 201]:
            print(f"✅ Updated amenities for record {record_id}")
        else:
            print(f"❌ Error updating record {record_id}: {response.text}")
    except Exception as e:
        print(f"⚠️ Exception updating record {record_id}: {e}")

def generate_amenities_html(origin):
    amenities_html = ""
    try:
        lat = float(origin[0])
        lng = float(origin[1])
    except (TypeError, ValueError):
        raise ValueError(f"Bad origin passed to generate_amenities_html: {origin}")

    print(f"\n=== Using origin: {lat}, {lng} ===\n")


    # Dictionary of MRT station names (lowercase) to official codes
    station_codes = {
        'admiralty': 'NS10',
        'aljunied': 'EW9',
        'ang mo kio': 'NS16',
        'aviation park': 'CR2',
        'bahar junction': 'JS7',
        'bartley': 'CC12',
        'bayfront': 'DT16 CE1',
        'bayshore': 'TE29',
        'beauty world': 'DT5',
        'bedok': 'EW5',
        'bedok north': 'DT29',
        'bedok reservoir': 'DT30',
        'bedok south': 'TE30',
        'bencoolen': 'DT21',
        'bendemeer': 'DT23',
        'bishan': 'NS17 CC15',
        'boon keng': 'NE9',
        'boon lay': 'EW27 JS8',
        'botanic gardens': 'DT9 CC19',
        'braddell': 'NS18',
        'bras basah': 'CC2',
        'bright hill': 'TE7',
        'buangkok': 'NE15',
        'bugis': 'EW12 DT14',
        'bukit batok': 'NS2',
        'bukit batok west': 'JE3',
        'bukit brown': 'CC18',
        'bukit gombak': 'NS3',
        'bukit panjang': 'DT1 BP6',
        'buona vista': 'EW21 CC22',
        'caldecott': 'CC17 TE9',
        'canberra': 'NS12',
        'cashew': 'DT2',
        'changi airport': 'CG2',
        'chinatown': 'NE4 DT19',
        'chinese garden': 'EW25',
        'choa chu kang': 'NS4 BP1',
        'city hall': 'NS25 EW13',
        'clarke quay': 'NE5',
        'clementi': 'EW23',
        'commonwealth': 'EW20',
        'dakota': 'CC8',
        'dhoby ghaut': 'NS24 NE6 CC1',
        'dover': 'EW22',
        'downtown': 'DT17',
        'esplanade': 'CC3',
        'eunos': 'EW7',
        'expo': 'CG1 DT35',
        'farrer park': 'NE8',
        'farrer road': 'CC20',
        'fort canning': 'DT20',
        'gardens by the bay': 'TE22',
        'geylang bahru': 'DT24',
        'great world': 'TE15',
        'gul circle': 'EW30',
        'harbourfront': 'NE1 CC29',
        'havelock': 'TE16',
        'haw par villa': 'CC25',
        'hillview': 'DT3',
        'holland village': 'CC21',
        'hougang': 'NE14',
        'joo koon': 'EW29',
        'jurong east': 'NS1 EW24 JE5',
        'kaki bukit': 'DT28',
        'kallang': 'EW10',
        'katong park': 'TE24',
        'kent ridge': 'CC24',
        'kembangan': 'EW6',
        'khatib': 'NS14',
        'king albert park': 'DT6',
        'kovan': 'NE13',
        'kranji': 'NS7',
        'labrador park': 'CC27',
        'lakeside': 'EW26',
        'lavender': 'EW11',
        'lentor': 'TE5',
        'little india': 'NE7 DT12',
        'lorong chuan': 'CC14',
        'macpherson': 'CC10 DT26',
        'marina bay': 'NS27 TE20 CE2',
        'marina south pier': 'NS28',
        'marine parade': 'TE26',
        'marine terrace': 'TE27',
        'marsiling': 'NS8',
        'mattar': 'DT25',
        'maxwell': 'TE18',
        'mayflower': 'TE6',
        'marymount': 'CC16',
        'mountbatten': 'CC7',
        'napier': 'TE12',
        'newton': 'NS21 DT11',
        'nicoll highway': 'CC5',
        'novena': 'NS20',
        'one-north': 'CC23',
        'orchard': 'NS22 TE14',
        'orchard boulevard': 'TE13',
        'outram park': 'EW16 NE3 TE17',
        'pasir panjang': 'CC26',
        'pasir ris': 'EW1',
        'paya lebar': 'EW8 CC9',
        'pioneer': 'EW28',
        'potong pasir': 'NE10',
        'promenade': 'CC4 DT15',
        'punggol': 'NE17 PTC',
        'queenstown': 'EW19',
        'raffles place': 'NS26 EW14',
        'redhill': 'EW18',
        'rochor': 'DT13',
        'sembawang': 'NS11',
        'sengkang': 'NE16 STC',
        'serangoon': 'NE12 CC13',
        'shenton way': 'TE19',
        'siglap': 'TE28',
        'simei': 'EW3',
        'sixth avenue': 'DT7',
        'somerset': 'NS23',
        'south view': 'BP2',
        'springleaf': 'TE4',
        'stadium': 'CC6',
        'stevens': 'DT10 TE11',
        'tai seng': 'CC11',
        'tampines': 'EW2 DT32',
        'tampines east': 'DT33',
        'tampines west': 'DT31',
        'tan kah kee': 'DT8',
        'tanah merah': 'EW4',
        'tanjong katong': 'TE25',
        'tanjong pagar': 'EW15',
        'tanjong rhu': 'TE23',
        'tawas': 'JS3',
        'telok ayer': 'DT18',
        'telok blangah': 'CC28',
        'tengah': 'JS1',
        'tiong bahru': 'EW17',
        'toa payoh': 'NS19',
        'tuas crescent': 'EW31',
        'tuas link': 'EW33',
        'tuas west road': 'EW32',
        'ubi': 'DT27',
        'upper changi': 'DT34',
        'upper thomson': 'TE8',
        'woodlands': 'NS9 TE2',
        'woodlands north': 'TE1',
        'woodlands south': 'TE3',
        'woodleigh': 'NE11',
        'yew tee': 'NS5',
        'yio chu kang': 'NS15',
        'yishun': 'NS13'
    }

    # Set of MOE primary school names (lowercase for matching)
    moe_primary_schools = set([
        'admiralty primary school', 'ahmad ibrahim primary school', 'ai tong school', 'alexandra primary school',
        'anchor green primary school', 'anderson primary school', 'ang mo kio primary school', 'anglo-chinese school (junior)',
        'anglo-chinese school (primary)', 'angsana primary school', 'beacon primary school', 'bedok green primary school',
        'bendemeer primary school', 'blangah rise primary school', 'boon lay garden primary school', 'bukit panjang primary school',
        'bukit timah primary school', 'bukit view primary school', 'canberra primary school', 'canossa catholic primary school',
        'cantonment primary school', 'casuarina primary school', 'catholic high school (primary)', 'cedar primary school',
        'changkat primary school', 'chij (katong) primary', 'chij (kellock)', 'chij our lady of good counsel',
        'chij our lady of the nativity', 'chij our lady queen of peace', 'chij primary (toa payoh)', 'chij st. nicholas girls\' school (primary section)',
        'chongfu school', 'chongzheng primary school', 'chua chu kang primary school', 'clementi primary school',
        'compassvale primary school', 'concord primary school', 'coral primary school', 'corporation primary school',
        'da qiao primary school', 'damai primary school', 'dazhong primary school', 'de la salle school',
        'east coast primary school', 'east spring primary school', 'east view primary school', 'edgefield primary school',
        'elias park primary school', 'endeavour primary school', 'evergreen primary school', 'fairfield methodist school (primary)',
        'farrer park primary school', 'fengshan primary school', 'fernvale primary school', 'first toa payoh primary school',
        'frontier primary school', 'fuchun primary school', 'fuhua primary school', 'gan eng seng primary school',
        'geylang methodist school (primary)', 'gongshang primary school', 'greendale primary school', 'greenridge primary school',
        'greenwood primary school', 'haig girls\' school', 'henry park primary school', 'holy innocents\' primary school',
        'hong wen school', 'horizon primary school', 'hougang primary school', 'huamin primary school',
        'innova primary school', 'jiemin primary school', 'jing shan primary school', 'junyuan primary school',
        'jurong primary school', 'jurong west primary school', 'juying primary school', 'keming primary school',
        'kheng cheng school', 'kong hwa school', 'kranji primary school', 'kuo chuan presbyterian primary school',
        'lakeside primary school', 'lianhua primary school', 'maha bodhi school', 'maris stella high school (primary section)',
        'marsiling primary school', 'marymount convent school', 'mayflower primary school', 'mee toh school',
        'meridian primary school', 'methodist girls\' school (primary)', 'montfort junior school', 'nan chiau primary school',
        'nan hua primary school', 'nanyang primary school', 'naval base primary school', 'new town primary school',
        'ngee ann primary school', 'northshore primary school', 'north spring primary school', 'north view primary school',
        'north vista primary school', 'northland primary school', 'northoaks primary school', 'oasis primary school',
        'opera estate primary school', 'palm view primary school', 'park view primary school', 'pasir ris primary school',
        'paya lebar methodist girls\' school (primary)', 'pei chun public school', 'pei hwa presbyterian primary school',
        'pei tong primary school', 'peiying primary school', 'pioneer primary school', 'poi ching school',
        'princess elizabeth primary school', 'punggol cove primary school', 'punggol green primary school', 'punggol primary school',
        'punggol view primary school', 'qifa primary school', 'qihua primary school', 'queenstown primary school',
        'radin mas primary school', 'raffles girls\' primary school', 'red swastika school', 'river valley primary school',
        'riverside primary school', 'rivervale primary school', 'rosyth school', 'rulang primary school',
        'sembawang primary school', 'sengkang green primary school', 'si ling primary school', 'seng kang primary school',
        'shuqun primary school', 'singapore chinese girls’ school (primary)', 'south view primary school', 'springdale primary school',
        'st. andrew\'s junior school', 'st. anthony\'s canossian primary school', 'st. anthony\'s primary school', 'st. gabriel\'s primary school',
        'st. hilda\'s primary school', 'st. joseph\'s institution junior', 'st. margaret\'s primary school', 'st. stephen\'s school',
        'tampines north primary school', 'tampines primary school', 'tanjong katong primary school', 'tao nan school',
        'teck ghee primary school', 'teck whye primary school', 'telok kurau primary school', 'temasek primary school',
        'townsville primary school', 'unity primary school', 'valour primary school', 'waterway primary school',
        'wellington primary school', 'west grove primary school', 'west spring primary school', 'west view primary school',
        'westwood primary school', 'white sands primary school', 'woodgrove primary school', 'woodlands primary school',
        'woodlands ring primary school', 'xinghua primary school', 'xingnan primary school', 'xinmin primary school',
        'xishan primary school', 'yangzheng primary school', 'yew tee primary'
    ])

    # Set of MOE secondary school names (lowercase for matching)
    moe_secondary_schools = set([
        'admiralty secondary school', 'ahmad ibrahim secondary school', 'anderson secondary school', 'anglican high school',
        'anglo-chinese school (barker road)', 'anglo-chinese school (independent)', 'ang mo kio secondary school', 'assumption english school',
        'bartley secondary school', 'beatty secondary school', 'bedok green secondary school', 'bedok south secondary school',
        'bedok view secondary school', 'bendemeer secondary school', 'boon lay secondary school', 'bowen secondary school',
        'broadrick secondary school', 'bukit batok secondary school', 'bukit merah secondary school', 'bukit panjang government high school',
        'bukit view secondary school', 'catholic high school', 'canberra secondary school', 'cedar girls\' secondary school',
        'changkat changi secondary school', 'chij katong convent (secondary)', 'chij secondary (toa payoh)', 'chij st. joseph\'s convent',
        'chij st. nicholas girls\' school', 'chij st. theresa\'s convent', 'chua chu kang secondary school', 'christ church secondary school',
        'chung cheng high school (main)', 'chung cheng high school (yishun)', 'clementi town secondary school', 'commonwealth secondary school',
        'compassvale secondary school', 'crescent girls\' school', 'damai secondary school', 'deyi secondary school',
        'dunearn secondary school', 'dunman high school', 'dunman secondary school', 'east spring secondary school',
        'edgefield secondary school', 'evergreen secondary school', 'fairfield methodist secondary school', 'fuchun secondary school',
        'fuhua secondary school', 'gan eng seng school', 'geylang methodist school (secondary)', 'greendale secondary school',
        'greenridgesecondary school', 'guangyang secondary school', 'hai sing catholic school', 'hillgrove secondary school',
        'holy innocents\' high school', 'hougang secondary school', 'hua yi secondary school', 'hwa chong institution',
        'junyuan secondary school', 'jurong secondary school', 'jurong west secondary school', 'jurongville secondary school',
        'kent ridge secondary school', 'kranji secondary school', 'kuo chuan presbyterian secondary school', 'loyong view secondary school',
        'manjusri secondary school', 'maris stella high school', 'marsiling secondary school', 'mayflower secondary school',
        'meridian secondary school', 'methodist girls\' school (secondary)', 'montfort secondary school', 'nan chiau high school',
        'nan hua high school', 'nanyang girls\' high school', 'national junior college', 'naval base secondary school',
        'new town secondary school', 'ngee ann secondary school', 'north vista secondary school', 'northbrooks secondary school',
        'northland secondary school', 'nus high school of mathematics and science', 'orchid park secondary school', 'outram secondary school',
        'pasir ris crest secondary school', 'pasir ris secondary school', 'paya lebar methodist girls\' school (secondary)', 'pei hwa secondary school',
        'peicai secondary school', 'peirce secondary school', 'presbyterian high school', 'punggol secondary school',
        'queenstown secondary school', 'queensway secondary school', 'raffles girls\' school (secondary)', 'raffles institution',
        'regent secondary school', 'riverside secondary school', 'river valley high school', 'st. andrew\'s secondary school',
        'st. patrick\'s school', 'school of science and technology, singapore', 'school of the arts, singapore', 'sembawang secondary school',
        'sengkang secondary school', 'serangoon garden secondary school', 'serangoon secondary school', 'singapore chinese girls\' school',
        'singapore sports school', 'springfield secondary school', 'st. anthony\'s canossian secondary school', 'st. gabriel\'s secondary school',
        'st. hilda\'s secondary school', 'st. margaret\'s secondary school', 'st. joseph\'s institution', 'swiss cottage secondary school',
        'tanglin secondary school', 'tampines secondary school', 'tanjong katong girls\' school', 'tanjong katong secondary school',
        'temasek junior college', 'temasek secondary school', 'unity secondary school', 'victoria school',
        'west spring secondary school', 'westwood secondary school', 'whitley secondary school', 'woodgrove secondary school',
        'woodlands ring secondary school', 'woodlands secondary school', 'xinmin secondary school', 'yio chu kang secondary school',
        'yishun secondary school', 'yishun town secondary school', 'yuan ching secondary school', 'yuhua secondary school',
        'yusof ishak secondary school', 'yuying secondary school', 'zhenghua secondary school', 'zhonghua secondary school',
        'san yu adventist school', 'madrasah aljunied al-islamiah', 'madrasah irsyad zuhri al-islamiah', 'madrasah al-arabiah al-islamiah',
        'madrasah al-maarif al-islamiah', 'madrasah alsagoff al-arabiah', 'madrasah wak tanjong al-islamiah', 'crest secondary school',
        'spectra secondary school'
    ])

    # Set of Singapore tertiary education institution names (lowercase for matching)
    singapore_tertiary_institutions = set([
        'national university of singapore', 'nanyang technological university', 'singapore management university',
        'singapore university of technology and design', 'singapore institute of technology', 'singapore university of social sciences',
        'singapore polytechnic', 'ngee ann polytechnic', 'temasek polytechnic', 'nanyang polytechnic', 'republic polytechnic',
        'ite college central', 'ite college east', 'ite college west',
        'kaplan singapore', 'james cook university singapore', 'psb academy', 'sim global education', 'management development institute of singapore',
        'curtin singapore', 'erc institute', 'east asia institute of management', 'tmc academy', 'london school of business and finance singapore',
        'lasalle college of the arts', 'nanyang academy of fine arts', 'digipen institute of technology singapore', 'insead asia campus', 's p jain school of global management',
        'university of nevada las vegas singapore', 'ngee ann adelaide education center', 'temple university singapore', 'queen margaret university asia campus',
        'tisch school of the arts', 'sorbonne-assas international law school', 'edhec risk institute', 'essec business school', 'university of chicago booth school of business',
        'asia pacific centre for management leadership', 'auston institute', 'm.a.d. school', 'bmc international college', 'design technology institute',
        'duke-nus medical school', 'german institute of science and technology', 'informatics academy', 'marketing institute of singapore',
        'johns hopkins in singapore division of biomedical sciences', 'melior international college', 'national institute of education', 'stansfield college',
        'singapore delft water alliance', 'university of the arts singapore', 'the university of newcastle', 'paris-panthéon-assas university', 'technical university of munich',
        'singapore-eth centre', 'newcastle university', 'university of glasgow', 'the culinary institute of america', 'st. gallen institute of management in asia',
        'ehl hospitality business school', 'amity global institute', 'bac college (singapore)', 'beacon international college', 'dimensions international college',
        'nanyang institute of management', 'raffles college of higher education', 'sish institute', 'singapore raffles music college', 'singapore institute of management'
    ])

    # List of shopping malls in Singapore
    shopping_malls_names = [
        '100 AM',
        '111 Somerset',
        '313@Somerset',
        'AMK Hub',
        'Alexandra Central',
        'Anchorpoint',
        'Aperia',
        'Balestier Hill Shopping Centre',
        'Bedok Mall',
        'Bedok Point',
        'Boon Lay Shopping Centre',
        'Bugis Junction',
        'Bugis+',
        'Bukit Panjang Plaza',
        'Bukit Timah Plaza',
        'Canberra Plaza',
        'Capitol Piazza',
        'Cathay Cineleisure Orchard',
        'Causeway Point',
        'Century Square',
        'Changi City Point',
        'Chinatown Point',
        'City Gate Mall',
        'City Square Mall',
        'Clarke Quay Central',
        'Clementi Mall',
        'Compass One',
        'Eastpoint Mall',
        'Far East Plaza',
        'Funan',
        'Gek Poh Shopping Centre',
        'Grantral Mall',
        'Great World',
        'Greenridge Shopping Centre',
        'Greenwich V',
        'HDB Hub',
        'HarbourFront Centre',
        'HillV2',
        'Holland Road Shopping Centre',
        'Hougang 1',
        'Hougang Green Shopping Mall',
        'Hougang Mall',
        'IMM',
        'ION Orchard',
        'Icon Village',
        'JCube',
        'Jewel Changi Airport',
        'Joo Chiat Complex',
        'Junction 8',
        'Junction 10',
        'Jurong Point',
        'KINEX',
        'Katong Square',
        'Katong V',
        'Keat Hong Shopping Centre',
        'Le Quest Mall',
        'Liang Court',
        'Limbang Shopping Centre',
        'Lot One',
        'Lucky Plaza',
        'Mandarin Gallery',
        'Marina Bay Sands Shoppes',
        'Marina Square',
        'Midpoint Orchard',
        'Millenia Walk',
        'Mustafa Centre',
        'NEX',
        'Ngee Ann City',
        'Northpoint City',
        'Novena Square',
        'Oasis Terraces',
        'One Holland Village',
        'One-North',
        'Orchard Central',
        'Orchard Gateway',
        'Orchard Towers',
        'Our Tampines Hub',
        'Paya Lebar Quarter',
        'Paya Lebar Square',
        'Paragon',
        'Parkway Parade',
        'Pasir Ris Mall',
        'Plaza Singapura',
        'Poiz Centre',
        'Punggol Plaza',
        'Raffles City',
        'Rivervale Mall',
        'Rochester Mall',
        'Sembawang Shopping Centre',
        'Sengkang Grand Mall',
        'Seletar Mall',
        'Serangoon Plaza',
        'Shaw House',
        'Sim Lim Square',
        'SingPost Centre',
        'Square 2',
        'Star Vista',
        'Suntec City',
        'Tampines 1',
        'Tampines Mall',
        'Tanglin Mall',
        'Tanjong Pagar Centre',
        'Tekka Centre',
        'The Atrium@Orchard',
        'The Centrepoint',
        'The Poiz Centre',
        'The Seletar Mall',
        'The Shoppes at Marina Bay Sands',
        'The South Beach',
        'The Star Vista',
        'Thomson Imperial Court',
        'Thomson Plaza',
        'Tiong Bahru Plaza',
        'United Square',
        'Upper Serangoon Shopping Centre',
        'Velocity@Novena Square',
        'VivoCity',
        'Waterway Point',
        'West Coast Plaza',
        'West Mall',
        'Westgate',
        'White Sands',
        'Wisma Atria',
        'Woodlands Mart',
        'YewTee Point',
        'YewTee Square',
        'Zhongshan Mall'
    ]

    # List of recreational areas, parks, and beaches in Singapore
    recreational_areas_names = [
        'Admiralty Park',
        'Bedok Reservoir Park',
        'Bishan-Ang Mo Kio Park',
        'Bukit Timah Nature Reserve',
        'Changi Beach Park',
        'Coney Island Park',
        'East Coast Park',
        'Fort Canning Park',
        'Jurong Lake Gardens',
        'MacRitchie Reservoir Park',
        'Merlion Park',
        'Pasir Ris Park',
        'Punggol Park',
        'Singapore Botanic Gardens',
        'Sungei Buloh Wetland Reserve',
        'Tiong Bahru Park',
        'West Coast Park',
        'Yishun Park',
        'Changi Beach',
        'East Coast Beach',
        'Pasir Ris Beach',
        'Punggol Beach',
        'Sembawang Beach',
        'Siloso Beach',
        'Palawan Beach',
        'Tanjong Beach',
        'Sentosa Beaches',
        'Sentosa Beach',
        'Sun Plaza Park',
        'Telok Blangah Hill Park',
        'Clementi Woods Park',
        'Woodlands Town Garden',
        'Bedok Town Park',
        'Punggol Waterway Park',
        'one-north Park',
        'Sembawang Hot Spring Park',
        'Henderson Waves Bridge',
        'The Learning Forest',
        'Kent Ridge Park',
        'Windsor Nature Park',
        'Mount Faber Park',
        'Bukit Batok Town Park',
        'Toa Payoh Town Park',
        'Sengkang Riverside Park',
        'Kallang Riverside Park'
    ]

    print(f"\n=== Using origin: {lat}, {lng} ===\n")
    origin = (lat, lng)
    # Find nearby shopping malls using predefined list
    shopping_malls_locations = []
    for name in shopping_malls_names:
        place_result = gmaps.places(query=name + ' Singapore')
        if 'results' in place_result and place_result['results']:
            place = place_result['results'][0]
            loc = place['geometry']['location']
            shopping_malls_locations.append((name, loc['lat'], loc['lng']))

        # Now, to handle distance_matrix limit of 25 destinations, split into batches
        batch_size = 25
        top_malls = []
        for i in range(0, len(shopping_malls_locations), batch_size):
            batch = shopping_malls_locations[i:i+batch_size]
            destinations_batch = [(lat, lng) for _, lat, lng in batch]
            if destinations_batch:
                distance_result = gmaps.distance_matrix(origins=[origin], destinations=destinations_batch)
                elements = distance_result['rows'][0]['elements']
                for j, (name, lat, lng) in enumerate(batch):
                    if elements[j]['status'] == 'OK':
                        dist_value = elements[j]['distance']['value']
                        dist_text = elements[j]['distance']['text']
                        top_malls.append((name, dist_text, dist_value))

        # Sort by dist_value and take top 3
        top_malls.sort(key=lambda x: x[2])
        top_malls = top_malls[:3]

        print("<h3>Shopping malls nearby:</h3>")
        amenities_html += "<h3>Shopping malls nearby:</h3>"
        if not top_malls:
            print("None found.")
            amenities_html += "None found."
        else:
            print("<ul>")
            amenities_html += "<ul>"
            for i, (name, dist, _) in enumerate(top_malls):
                print(f"<li>{name} – {dist} away</li>")
                amenities_html += f"<li>{name} – {dist} away</li>"
            print("</ul>")
            amenities_html += "</ul>"

        # Find nearby MRT stations (using 'subway_station' type), ranked by distance
        places_result_mrt = gmaps.places_nearby(
            location=origin,
            type='subway_station',
            rank_by='distance'
        )

        # Extract top 3 MRT stations
        top_mrt = places_result_mrt['results'][:3]

        # Get destinations as lat/lng tuples for precision
        destinations_mrt = [(station['geometry']['location']['lat'], station['geometry']['location']['lng']) for station in top_mrt]

        print("<h3>MRT stations nearby:</h3>")
        amenities_html += "<h3>MRT stations nearby:</h3>"

        if not top_mrt:
            amenities_html += "None found."
            print("None found.")
        else:
            print("<ul>")
            amenities_html += "<ul>"

            distance_result_mrt = gmaps.distance_matrix(origins=[origin], destinations=destinations_mrt)
            for i, station in enumerate(top_mrt):
                name = station['name']
                code = station_codes.get(name.lower(), 'Unknown')
                full_name = f"{name} ({code})"
                distance = distance_result_mrt['rows'][0]['elements'][i]['distance']['text']
                print(f"<li>{full_name} – {distance} away</li>")
                amenities_html += f"<li>{full_name} – {distance} away</li>"

            print("</ul>")
            amenities_html += "</ul>"

            

        # Find nearby primary schools, ranked by distance
        places_result_primary = gmaps.places_nearby(
            location=origin,
            keyword='primary school',
            type='school',
            rank_by='distance'
        )

        # Extract candidates and filter to MOE primary schools
        primary_candidates = places_result_primary['results']
        filtered_primary = [school for school in primary_candidates if school['name'].lower() in moe_primary_schools]

        # Take top 3 from filtered
        top_primary = filtered_primary[:3]

        # Get destinations as lat/lng tuples for precision
        destinations_primary = [(school['geometry']['location']['lat'], school['geometry']['location']['lng']) for school in top_primary]

        print("<h3>Primary schools nearby:</h3>")
        amenities_html += "<h3>Primary schools nearby:</h3>"
        if not top_primary:
            print("None found.")
            amenities_html += "None found."

        else:
            print("<ul>")
            amenities_html += "<ul>"

            distance_result_primary = gmaps.distance_matrix(origins=[origin], destinations=destinations_primary)
            for i, school in enumerate(top_primary):
                name = school['name']
                distance = distance_result_primary['rows'][0]['elements'][i]['distance']['text']
                print(f"<li>{name} – {distance} away</li>")
                amenities_html += f"<li>{name} – {distance} away</li>"

            print("</ul>")
            amenities_html += "</ul>"


        # Find nearby secondary schools, ranked by distance
        places_result_secondary = gmaps.places_nearby(
            location=origin,
            keyword='secondary school',
            type='school',
            rank_by='distance'
        )

        # Extract candidates and filter to MOE secondary schools
        secondary_candidates = places_result_secondary['results']
        filtered_secondary = [school for school in secondary_candidates if school['name'].lower() in moe_secondary_schools]

        # Take top 3 from filtered
        top_secondary = filtered_secondary[:3]

        # Get destinations as lat/lng tuples for precision
        destinations_secondary = [(school['geometry']['location']['lat'], school['geometry']['location']['lng']) for school in top_secondary]

        print("<h3>Secondary schools nearby:</h3>")
        amenities_html += "<h3>Secondary schools nearby:</h3>"

        if not top_secondary:
            print("None found.")
            amenities_html += "None found."

        else:
            print("<ul>")
            amenities_html += "<ul>"

            distance_result_secondary = gmaps.distance_matrix(origins=[origin], destinations=destinations_secondary)
            for i, school in enumerate(top_secondary):
                name = school['name']
                distance = distance_result_secondary['rows'][0]['elements'][i]['distance']['text']
                print(f"<li>{name} – {distance} away</li>")
                amenities_html += f"<li>{name} – {distance} away</li>"

            print("</ul>")
            amenities_html += "</ul>"


        # Find nearby international schools, ranked by distance
        places_result_international = gmaps.places_nearby(
            location=origin,
            keyword='international school',
            type='school',
            rank_by='distance'
        )

        # Extract top 3 international schools
        top_international = places_result_international['results'][:3]

        # Get destinations as lat/lng tuples for precision
        destinations_international = [(school['geometry']['location']['lat'], school['geometry']['location']['lng']) for school in top_international]

        print("<h3>International schools nearby:</h3>")
        amenities_html += "<h3>International schools nearby:</h3>"

        if not top_international:
            print("None found.")
            amenities_html += "None found."
        else:
            print("<ul>")
            amenities_html += "<ul>"
            distance_result_international = gmaps.distance_matrix(origins=[origin], destinations=destinations_international)
            for i, school in enumerate(top_international):
                name = school['name']
                distance = distance_result_international['rows'][0]['elements'][i]['distance']['text']
                print(f"<li>{name} – {distance} away</li>")
                amenities_html += f"<li>{name} – {distance} away</li>"
            print("</ul>")
            amenities_html += "</ul>"


        # Find nearby tertiary education institutions, ranked by distance
        # To make it robust, use a predefined list of known institutions and calculate distances to them
        tertiary_institutions_names = [
            'National University of Singapore',
            'Nanyang Technological University',
            'Singapore Management University',
            'Singapore University of Technology and Design',
            'Singapore Institute of Technology',
            'Singapore University of Social Sciences',
            'Singapore Polytechnic',
            'Ngee Ann Polytechnic',
            'Temasek Polytechnic',
            'Nanyang Polytechnic',
            'Republic Polytechnic',
            'ITE College Central',
            'ITE College East',
            'ITE College West',
            'Kaplan Singapore',
            'James Cook University Singapore',
            'PSB Academy',
            'SIM Global Education',
            'Management Development Institute of Singapore',
            'Curtin Singapore',
            'ERC Institute',
            'East Asia Institute of Management',
            'TMC Academy',
            'London School of Business and Finance Singapore',
            'LASALLE College of the Arts',
            'Nanyang Academy of Fine Arts',
            'DigiPen Institute of Technology Singapore',
            'INSEAD Asia Campus',
            'S P Jain School of Global Management',
            'University of Nevada Las Vegas Singapore',
            'Ngee Ann Adelaide Education Center',
            'Temple University Singapore',
            'Queen Margaret University Asia Campus',
            'Tisch School of the Arts',
            'Sorbonne-Assas International Law School',
            'EDHEC Risk Institute',
            'ESSEC Business School',
            'University of Chicago Booth School of Business',
            'Asia Pacific Centre for Management Leadership',
            'Auston Institute',
            'M.A.D. School',
            'BMC International College',
            'Design Technology Institute',
            'Duke-NUS Medical School',
            'German Institute of Science and Technology',
            'Informatics Academy',
            'Marketing Institute of Singapore',
            'Johns Hopkins in Singapore Division of Biomedical Sciences',
            'Melior International College',
            'National Institute of Education',
            'Stansfield College',
            'Singapore Delft Water Alliance',
            'University of the Arts Singapore',
            'The University of Newcastle',
            'Paris-Panthéon-Assas University',
            'Technical University of Munich',
            'Singapore-ETH Centre',
            'Newcastle University',
            'University of Glasgow',
            'The Culinary Institute of America',
            'St. Gallen Institute of Management in Asia',
            'EHL Hospitality Business School',
            'Amity Global Institute',
            'BAC College (Singapore)',
            'Beacon International College',
            'DIMENSIONS International College',
            'Nanyang Institute of Management',
            'Raffles College of Higher Education',
            'SISH Institute',
            'Singapore Raffles Music College',
            'Singapore Institute of Management'
        ]

        # Find locations of all tertiary institutions
        tertiary_locations = []
        for name in tertiary_institutions_names:
            place_result = gmaps.places(query=name + ' Singapore')
            if 'results' in place_result and place_result['results']:
                place = place_result['results'][0]
                loc = place['geometry']['location']
                tertiary_locations.append((name, loc['lat'], loc['lng']))

        # Now, to handle distance_matrix limit of 25 destinations, split into batches
        batch_size = 25
        top_tertiary = []
        for i in range(0, len(tertiary_locations), batch_size):
            batch = tertiary_locations[i:i+batch_size]
            destinations_batch = [(lat, lng) for _, lat, lng in batch]
            if destinations_batch:
                distance_result = gmaps.distance_matrix(origins=[origin], destinations=destinations_batch)
                elements = distance_result['rows'][0]['elements']
                for j, (name, lat, lng) in enumerate(batch):
                    if elements[j]['status'] == 'OK':
                        dist_value = elements[j]['distance']['value']
                        dist_text = elements[j]['distance']['text']
                        top_tertiary.append((name, dist_text, dist_value))

        # Sort by dist_value and take top 3
        top_tertiary.sort(key=lambda x: x[2])
        top_tertiary = top_tertiary[:3]

        print("<h3>Tertiary education institutions nearby:</h3>")
        amenities_html += "<h3>Tertiary education institutions nearby:</h3>"

        if not top_tertiary:
            print("None found.")
            amenities_html += "None found."

        else:
            print("<ul>")
            amenities_html += "<ul>"

            for i, (name, dist, _) in enumerate(top_tertiary):
                print(f"<li>{name} – {dist} away</li>")
                amenities_html += f"<li>{name} – {dist} away</li>"

            print("</ul>")
            amenities_html += "</ul>"


        # Find nearby hospitals, ranked by distance
        places_result_hospitals = gmaps.places_nearby(
            location=origin,
            type='hospital',
            rank_by='distance'
        )

        # Extract top 3 hospitals
        top_hospitals = places_result_hospitals['results'][:3]

        # Get destinations as lat/lng tuples for precision
        destinations_hospitals = [(hospital['geometry']['location']['lat'], hospital['geometry']['location']['lng']) for hospital in top_hospitals]

        # Find nearby clinics (using 'doctor' type), ranked by distance
        places_result_clinics = gmaps.places_nearby(
            location=origin,
            type='doctor',
            rank_by='distance'
        )

        # Extract top 3 clinics
        top_clinics = places_result_clinics['results'][:3]

        # Get destinations as lat/lng tuples for precision
        destinations_clinics = [(clinic['geometry']['location']['lat'], clinic['geometry']['location']['lng']) for clinic in top_clinics]

        # Combine for hospitals and clinics
        all_destinations = destinations_hospitals + destinations_clinics
        print("<h3>Hospitals and clinics nearby:</h3>")
        amenities_html += "<h3>Hospitals and clinics nearby:</h3>"

        if not all_destinations:
            print("None found.")
            amenities_html += "None found."

        else:
            distance_result_medical = gmaps.distance_matrix(origins=[origin], destinations=all_destinations)
            elements = distance_result_medical['rows'][0]['elements']
            medical_list = []
            seen = set()
            offset = 0
            for i, hospital in enumerate(top_hospitals):
                elem = elements[offset + i]
                if elem['status'] == 'OK':
                    dist_value = elem.get('distance', {}).get('value', float('inf'))
                    dist_text = elem.get('distance', {}).get('text', 'N/A')
                    name = hospital['name']
                    if name not in seen:
                        medical_list.append((dist_value, name, dist_text))
                        seen.add(name)
            offset += len(top_hospitals)
            for i, clinic in enumerate(top_clinics):
                elem = elements[offset + i]
                if elem['status'] == 'OK':
                    dist_value = elem.get('distance', {}).get('value', float('inf'))
                    dist_text = elem.get('distance', {}).get('text', 'N/A')
                    name = clinic['name']
                    if name not in seen:
                        medical_list.append((dist_value, name, dist_text))
                        seen.add(name)
            medical_list.sort(key=lambda x: x[0])
            top_medical = medical_list[:3]
            if not top_medical:
                print("None found.")
                amenities_html += "None found."

            else:
                print("<ul>")
                amenities_html += "<ul>"

                for i, (dv, name, dist) in enumerate(top_medical):
                    print(f"<li>{name} – {dist} away</li>")
                    amenities_html += f"<li>{name} – {dist} away</li>"
                print("</ul>")
                amenities_html += "</ul>"


        # Find nearby recreational areas, parks or beaches using predefined list
        recreational_areas_locations = []
        for name in recreational_areas_names:
            place_result = gmaps.places(query=name + ' Singapore')
            if 'results' in place_result and place_result['results']:
                place = place_result['results'][0]
                loc = place['geometry']['location']
                recreational_areas_locations.append((name, loc['lat'], loc['lng']))

        # Now, to handle distance_matrix limit of 25 destinations, split into batches
        batch_size = 25
        top_recreational = []
        for i in range(0, len(recreational_areas_locations), batch_size):
            batch = recreational_areas_locations[i:i+batch_size]
            destinations_batch = [(lat, lng) for _, lat, lng in batch]
            if destinations_batch:
                distance_result = gmaps.distance_matrix(origins=[origin], destinations=destinations_batch)
                elements = distance_result['rows'][0]['elements']
                for j, (name, lat, lng) in enumerate(batch):
                    if elements[j]['status'] == 'OK':
                        dist_value = elements[j]['distance']['value']
                        dist_text = elements[j]['distance']['text']
                        top_recreational.append((name, dist_text, dist_value))

        # Sort by dist_value and take top 3
        top_recreational.sort(key=lambda x: x[2])
        top_recreational = top_recreational[:3]

        print("<h3>Recreational areas, parks or beaches nearby:</h3>")
        amenities_html += "<h3>Recreational areas, parks or beaches nearby:</h3>"

        if not top_recreational:
            print("None found.")
            amenities_html += "None found."

        else:
            print("<ul>")
            amenities_html += "<ul>"

            for i, (name, dist, _) in enumerate(top_recreational):
                print(f"<li>{name} – {dist} away</li>")
                amenities_html += f"<li>{name} – {dist} away</li>"
            print("</ul>")
            amenities_html += "</ul>"

        return amenities_html

def get_first_5_properties():
    """Fetch the first 5 Airtable records that need amenities update."""
    records = []
    offset = None

    while True:
        params = {
            "fields[]": [
                "Google Map Lat",
                "Google Map Lng",
                "Amenities Nearby",
                "Lat Lng Input"
            ],
            "pageSize": 100  # fetch more per request to filter
        }
        if offset:
            params["offset"] = offset

        r = requests.get(AIRTABLE_INPUT_URL, headers=HEADERS, params=params, timeout=120)
        r.raise_for_status()
        data = r.json()

        for rec in data.get("records", []):
            fields = rec.get("fields", {})
            lat = fields.get("Google Map Lat")
            lng = fields.get("Google Map Lng")
            lat_lng_input = fields.get("Lat Lng Input", "")
            amenities = fields.get("Amenities Nearby", "")

            if lat and lng and lat_lng_input == "Updated" and not (amenities and amenities.strip()):
                records.append({
                    "id": rec["id"],
                    "Google Map Lat": lat,
                    "Google Map Lng": lng,
                    "Lat Lng Input": lat_lng_input,
                    "Amenities Nearby": amenities
                })

                if len(records) >= 5:
                    return records

        offset = data.get("offset")
        if not offset:
            break

    return records

def main():
    properties = get_first_5_properties()
    print(f"📌 Found {len(properties)} properties with lat/lng.")

    for prop in properties:
        record_id = prop["id"]
        lat = prop.get("Google Map Lat")
        lng = prop.get("Google Map Lng")
        lat_lng_input = prop.get("Lat Lng Input", "")
        existing_amenities = prop.get("Amenities Nearby", "")

        if not (lat and lng and lat_lng_input == "Updated"):
            print(f"⏩ Skipping {record_id} — Missing lat/lng or not marked 'Updated'")
            continue

        if existing_amenities and existing_amenities.strip():
            print(f"⏩ Skipping {record_id} — Amenities already filled.")
            continue

        origin = (lat, lng)
        print(f"🌐 Generating amenities for property {record_id} at {origin}")

        amenities_html = generate_amenities_html(origin)
        update_amenities_in_airtable(record_id, amenities_html)
        time.sleep(0.3)  # avoid rate limit


if __name__ == "__main__":
    main()


# def get_first_5_properties():
#     """Fetch first 5 property records from Airtable with lat/lng and Lat Lng Input."""
#     records = []
#     params = {
#         "fields[]": [
#             "Google Map Lat",
#             "Google Map Lng",
#             "Amenities Nearby",
#             "Lat Lng Input"
#         ],
#         "maxRecords": 5
#     }
#     r = requests.get(AIRTABLE_INPUT_URL, headers=HEADERS, params=params, timeout=120)
#     r.raise_for_status()
#     data = r.json()

#     for rec in data.get("records", []):
#         fields = rec.get("fields", {})
#         lat = fields.get("Google Map Lat")
#         lng = fields.get("Google Map Lng")
#         lat_lng_input = fields.get("Lat Lng Input", "")
#         amenities_existing = fields.get("Amenities Nearby", "")

#         records.append({
#             "id": rec["id"],
#             "Google Map Lat": lat,
#             "Google Map Lng": lng,
#             "Lat Lng Input": lat_lng_input,
#             "Amenities Nearby": amenities_existing
#         })

#     return records


#################### temp 

# !pip install googlemaps

# "<h3>Shopping malls nearby:</h3>
# <ul>
# <li>Aperia – 4.5 km away</li>
# <li>KINEX – 4.7 km away</li>
# <li>Paya Lebar Quarter – 4.9 km away</li>
# </ul>
# <h3>MRT stations nearby:</h3>
# <ul>
# <li>Tanjong Rhu (TE23) – 0.9 km away</li>
# <li>Stadium (CC6) – 1.7 km away</li>
# <li>Nicoll Highway (CC5) – 3.7 km away</li>
# </ul>
# <h3>Primary schools nearby:</h3>
# <ul>
# <li>Kong Hwa School – 4.2 km away</li>
# <li>Geylang Methodist School (Primary) – 4.4 km away</li>
# <li>Farrer Park Primary School – 6.8 km away</li>
# </ul>
# <h3>Secondary schools nearby:</h3>
# <ul>
# <li>Dunman High School – 1.5 km away</li>
# <li>Broadrick Secondary School – 2.9 km away</li>
# <li>Chung Cheng High School (Main) – 3.8 km away</li>
# </ul>
# <h3>International schools nearby:</h3>
# <ul>
# <li>Olympiad International School – 3.7 km away</li>
# <li>HFSE International School in Singapore - 223@MB – 3.6 km away</li>
# <li>HWA International School @MSQ Campus – 9.7 km away</li>
# </ul>
# <h3>Tertiary education institutions nearby:</h3>
# <ul>
# <li>ERC Institute – 3.1 km away</li>
# <li>Marketing Institute of Singapore – 3.2 km away</li>
# <li>James Cook University Singapore – 4.4 km away</li>
# </ul>
# <h3>Hospitals and clinics nearby:</h3>
# <ul>
# <li>Venusia Aesthetic By 3Sixty° Lab – 1.7 km away</li>
# <li>Newport Dental – 1.7 km away</li>
# <li>Southbank – 4.8 km away</li>
# </ul>
# <h3>Recreational areas, parks or beaches nearby:</h3>
# <ul>
# <li>Kallang Riverside Park – 4.6 km away</li>
# <li>East Coast Park – 6.2 km away</li>
# <li>East Coast Beach – 6.4 km away</li>
# </ul>"

# going to use jae's code
# import time
# import requests
# import googlemaps

# # =============== CONFIG (HARDCODED) ===============
# # Airtable
# AIRTABLE_API_KEY = "pat2WsZZK3mMRPkua.51d5ffef9db33b0b866b55870f74343ae70d132f2481f1af2de5456b5622bd50"
# AIRTABLE_BASE_ID = "app79G4gcDC3l2f4g"
# AIRTABLE_TABLE_ID = "tblLu03udJ2S5fptj"
# AIRTABLE_VIEW_ID = "viwegaYlquPC7KgS5"
# BASE_URL = f"https://api.airtable.com/v0/{AIRTABLE_BASE_ID}/{AIRTABLE_TABLE_ID}"
# HEADERS = {
#     "Authorization": f"Bearer {AIRTABLE_API_KEY}",
#     "Content-Type": "application/json"
# }

# # Google Maps API
# GOOGLE_API_KEY = "AIzaSyAmHIhFcHWiB-uSnY7G-uqtLi2AjqONyyM"
# gmaps = googlemaps.Client(key=GOOGLE_API_KEY)

# # =============== DATA LISTS FROM FIRST SCRIPT ===============
# # MRT station codes
# station_codes = {
#     'admiralty': 'NS10',
#     'aljunied': 'EW9',
#     'ang mo kio': 'NS16',
#     'aviation park': 'CR2',
#     'bahar junction': 'JS7',
#     'bartley': 'CC12',
#     'bayfront': 'DT16 CE1',
#     'bayshore': 'TE29',
#     'beauty world': 'DT5',
#     'bedok': 'EW5',
#     'bedok north': 'DT29',
#     'bedok reservoir': 'DT30',
#     'bedok south': 'TE30',
#     'bencoolen': 'DT21',
#     'bendemeer': 'DT23',
#     'bishan': 'NS17 CC15',
#     'boon keng': 'NE9',
#     'boon lay': 'EW27 JS8',
#     'botanic gardens': 'DT9 CC19',
#     'braddell': 'NS18',
#     'bras basah': 'CC2',
#     'bright hill': 'TE7',
#     'buangkok': 'NE15',
#     'bugis': 'EW12 DT14',
#     'bukit batok': 'NS2',
#     'bukit batok west': 'JE3',
#     'bukit brown': 'CC18',
#     'bukit gombak': 'NS3',
#     'bukit panjang': 'DT1 BP6',
#     'buona vista': 'EW21 CC22',
#     'caldecott': 'CC17 TE9',
#     'canberra': 'NS12',
#     'cashew': 'DT2',
#     'changi airport': 'CG2',
#     'chinatown': 'NE4 DT19',
#     'chinese garden': 'EW25',
#     'choa chu kang': 'NS4 BP1',
#     'city hall': 'NS25 EW13',
#     'clarke quay': 'NE5',
#     'clementi': 'EW23',
#     'commonwealth': 'EW20',
#     'dakota': 'CC8',
#     'dhoby ghaut': 'NS24 NE6 CC1',
#     'dover': 'EW22',
#     'downtown': 'DT17',
#     'esplanade': 'CC3',
#     'eunos': 'EW7',
#     'expo': 'CG1 DT35',
#     'farrer park': 'NE8',
#     'farrer road': 'CC20',
#     'fort canning': 'DT20',
#     'gardens by the bay': 'TE22',
#     'geylang bahru': 'DT24',
#     'great world': 'TE15',
#     'gul circle': 'EW30',
#     'harbourfront': 'NE1 CC29',
#     'havelock': 'TE16',
#     'haw par villa': 'CC25',
#     'hillview': 'DT3',
#     'holland village': 'CC21',
#     'hougang': 'NE14',
#     'joo koon': 'EW29',
#     'jurong east': 'NS1 EW24 JE5',
#     'kaki bukit': 'DT28',
#     'kallang': 'EW10',
#     'katong park': 'TE24',
#     'kent ridge': 'CC24',
#     'kembangan': 'EW6',
#     'khatib': 'NS14',
#     'king albert park': 'DT6',
#     'kovan': 'NE13',
#     'kranji': 'NS7',
#     'labrador park': 'CC27',
#     'lakeside': 'EW26',
#     'lavender': 'EW11',
#     'lentor': 'TE5',
#     'little india': 'NE7 DT12',
#     'lorong chuan': 'CC14',
#     'macpherson': 'CC10 DT26',
#     'marina bay': 'NS27 TE20 CE2',
#     'marina south pier': 'NS28',
#     'marine parade': 'TE26',
#     'marine terrace': 'TE27',
#     'marsiling': 'NS8',
#     'mattar': 'DT25',
#     'maxwell': 'TE18',
#     'mayflower': 'TE6',
#     'marymount': 'CC16',
#     'mountbatten': 'CC7',
#     'napier': 'TE12',
#     'newton': 'NS21 DT11',
#     'nicoll highway': 'CC5',
#     'novena': 'NS20',
#     'one-north': 'CC23',
#     'orchard': 'NS22 TE14',
#     'orchard boulevard': 'TE13',
#     'outram park': 'EW16 NE3 TE17',
#     'pasir panjang': 'CC26',
#     'pasir ris': 'EW1',
#     'paya lebar': 'EW8 CC9',
#     'pioneer': 'EW28',
#     'potong pasir': 'NE10',
#     'promenade': 'CC4 DT15',
#     'punggol': 'NE17 PTC',
#     'queenstown': 'EW19',
#     'raffles place': 'NS26 EW14',
#     'redhill': 'EW18',
#     'rochor': 'DT13',
#     'sembawang': 'NS11',
#     'sengkang': 'NE16 STC',
#     'serangoon': 'NE12 CC13',
#     'shenton way': 'TE19',
#     'siglap': 'TE28',
#     'simei': 'EW3',
#     'sixth avenue': 'DT7',
#     'somerset': 'NS23',
#     'south view': 'BP2',
#     'springleaf': 'TE4',
#     'stadium': 'CC6',
#     'stevens': 'DT10 TE11',
#     'tai seng': 'CC11',
#     'tampines': 'EW2 DT32',
#     'tampines east': 'DT33',
#     'tampines west': 'DT31',
#     'tan kah kee': 'DT8',
#     'tanah merah': 'EW4',
#     'tanjong katong': 'TE25',
#     'tanjong pagar': 'EW15',
#     'tanjong rhu': 'TE23',
#     'tawas': 'JS3',
#     'telok ayer': 'DT18',
#     'telok blangah': 'CC28',
#     'tengah': 'JS1',
#     'tiong bahru': 'EW17',
#     'toa payoh': 'NS19',
#     'tuas crescent': 'EW31',
#     'tuas link': 'EW33',
#     'tuas west road': 'EW32',
#     'ubi': 'DT27',
#     'upper changi': 'DT34',
#     'upper thomson': 'TE8',
#     'woodlands': 'NS9 TE2',
#     'woodlands north': 'TE1',
#     'woodlands south': 'TE3',
#     'woodleigh': 'NE11',
#     'yew tee': 'NS5',
#     'yio chu kang': 'NS15',
#     'yishun': 'NS13'
# }


# # Set of MOE primary school names (lowercase for matching)
# moe_primary_schools = set([
#     'admiralty primary school', 'ahmad ibrahim primary school', 'ai tong school', 'alexandra primary school',
#     'anchor green primary school', 'anderson primary school', 'ang mo kio primary school', 'anglo-chinese school (junior)',
#     'anglo-chinese school (primary)', 'angsana primary school', 'beacon primary school', 'bedok green primary school',
#     'bendemeer primary school', 'blangah rise primary school', 'boon lay garden primary school', 'bukit panjang primary school',
#     'bukit timah primary school', 'bukit view primary school', 'canberra primary school', 'canossa catholic primary school',
#     'cantonment primary school', 'casuarina primary school', 'catholic high school (primary)', 'cedar primary school',
#     'changkat primary school', 'chij (katong) primary', 'chij (kellock)', 'chij our lady of good counsel',
#     'chij our lady of the nativity', 'chij our lady queen of peace', 'chij primary (toa payoh)', 'chij st. nicholas girls\' school (primary section)',
#     'chongfu school', 'chongzheng primary school', 'chua chu kang primary school', 'clementi primary school',
#     'compassvale primary school', 'concord primary school', 'coral primary school', 'corporation primary school',
#     'da qiao primary school', 'damai primary school', 'dazhong primary school', 'de la salle school',
#     'east coast primary school', 'east spring primary school', 'east view primary school', 'edgefield primary school',
#     'elias park primary school', 'endeavour primary school', 'evergreen primary school', 'fairfield methodist school (primary)',
#     'farrer park primary school', 'fengshan primary school', 'fernvale primary school', 'first toa payoh primary school',
#     'frontier primary school', 'fuchun primary school', 'fuhua primary school', 'gan eng seng primary school',
#     'geylang methodist school (primary)', 'gongshang primary school', 'greendale primary school', 'greenridge primary school',
#     'greenwood primary school', 'haig girls\' school', 'henry park primary school', 'holy innocents\' primary school',
#     'hong wen school', 'horizon primary school', 'hougang primary school', 'huamin primary school',
#     'innova primary school', 'jiemin primary school', 'jing shan primary school', 'junyuan primary school',
#     'jurong primary school', 'jurong west primary school', 'juying primary school', 'keming primary school',
#     'kheng cheng school', 'kong hwa school', 'kranji primary school', 'kuo chuan presbyterian primary school',
#     'lakeside primary school', 'lianhua primary school', 'maha bodhi school', 'maris stella high school (primary section)',
#     'marsiling primary school', 'marymount convent school', 'mayflower primary school', 'mee toh school',
#     'meridian primary school', 'methodist girls\' school (primary)', 'montfort junior school', 'nan chiau primary school',
#     'nan hua primary school', 'nanyang primary school', 'naval base primary school', 'new town primary school',
#     'ngee ann primary school', 'northshore primary school', 'north spring primary school', 'north view primary school',
#     'north vista primary school', 'northland primary school', 'northoaks primary school', 'oasis primary school',
#     'opera estate primary school', 'palm view primary school', 'park view primary school', 'pasir ris primary school',
#     'paya lebar methodist girls\' school (primary)', 'pei chun public school', 'pei hwa presbyterian primary school',
#     'pei tong primary school', 'peiying primary school', 'pioneer primary school', 'poi ching school',
#     'princess elizabeth primary school', 'punggol cove primary school', 'punggol green primary school', 'punggol primary school',
#     'punggol view primary school', 'qifa primary school', 'qihua primary school', 'queenstown primary school',
#     'radin mas primary school', 'raffles girls\' primary school', 'red swastika school', 'river valley primary school',
#     'riverside primary school', 'rivervale primary school', 'rosyth school', 'rulang primary school',
#     'sembawang primary school', 'sengkang green primary school', 'si ling primary school', 'seng kang primary school',
#     'shuqun primary school', 'singapore chinese girls’ school (primary)', 'south view primary school', 'springdale primary school',
#     'st. andrew\'s junior school', 'st. anthony\'s canossian primary school', 'st. anthony\'s primary school', 'st. gabriel\'s primary school',
#     'st. hilda\'s primary school', 'st. joseph\'s institution junior', 'st. margaret\'s primary school', 'st. stephen\'s school',
#     'tampines north primary school', 'tampines primary school', 'tanjong katong primary school', 'tao nan school',
#     'teck ghee primary school', 'teck whye primary school', 'telok kurau primary school', 'temasek primary school',
#     'townsville primary school', 'unity primary school', 'valour primary school', 'waterway primary school',
#     'wellington primary school', 'west grove primary school', 'west spring primary school', 'west view primary school',
#     'westwood primary school', 'white sands primary school', 'woodgrove primary school', 'woodlands primary school',
#     'woodlands ring primary school', 'xinghua primary school', 'xingnan primary school', 'xinmin primary school',
#     'xishan primary school', 'yangzheng primary school', 'yew tee primary'
# ])

# # Set of MOE secondary school names (lowercase for matching)
# moe_secondary_schools = set([
#     'admiralty secondary school', 'ahmad ibrahim secondary school', 'anderson secondary school', 'anglican high school',
#     'anglo-chinese school (barker road)', 'anglo-chinese school (independent)', 'ang mo kio secondary school', 'assumption english school',
#     'bartley secondary school', 'beatty secondary school', 'bedok green secondary school', 'bedok south secondary school',
#     'bedok view secondary school', 'bendemeer secondary school', 'boon lay secondary school', 'bowen secondary school',
#     'broadrick secondary school', 'bukit batok secondary school', 'bukit merah secondary school', 'bukit panjang government high school',
#     'bukit view secondary school', 'catholic high school', 'canberra secondary school', 'cedar girls\' secondary school',
#     'changkat changi secondary school', 'chij katong convent (secondary)', 'chij secondary (toa payoh)', 'chij st. joseph\'s convent',
#     'chij st. nicholas girls\' school', 'chij st. theresa\'s convent', 'chua chu kang secondary school', 'christ church secondary school',
#     'chung cheng high school (main)', 'chung cheng high school (yishun)', 'clementi town secondary school', 'commonwealth secondary school',
#     'compassvale secondary school', 'crescent girls\' school', 'damai secondary school', 'deyi secondary school',
#     'dunearn secondary school', 'dunman high school', 'dunman secondary school', 'east spring secondary school',
#     'edgefield secondary school', 'evergreen secondary school', 'fairfield methodist secondary school', 'fuchun secondary school',
#     'fuhua secondary school', 'gan eng seng school', 'geylang methodist school (secondary)', 'greendale secondary school',
#     'greenridgesecondary school', 'guangyang secondary school', 'hai sing catholic school', 'hillgrove secondary school',
#     'holy innocents\' high school', 'hougang secondary school', 'hua yi secondary school', 'hwa chong institution',
#     'junyuan secondary school', 'jurong secondary school', 'jurong west secondary school', 'jurongville secondary school',
#     'kent ridge secondary school', 'kranji secondary school', 'kuo chuan presbyterian secondary school', 'loyong view secondary school',
#     'manjusri secondary school', 'maris stella high school', 'marsiling secondary school', 'mayflower secondary school',
#     'meridian secondary school', 'methodist girls\' school (secondary)', 'montfort secondary school', 'nan chiau high school',
#     'nan hua high school', 'nanyang girls\' high school', 'national junior college', 'naval base secondary school',
#     'new town secondary school', 'ngee ann secondary school', 'north vista secondary school', 'northbrooks secondary school',
#     'northland secondary school', 'nus high school of mathematics and science', 'orchid park secondary school', 'outram secondary school',
#     'pasir ris crest secondary school', 'pasir ris secondary school', 'paya lebar methodist girls\' school (secondary)', 'pei hwa secondary school',
#     'peicai secondary school', 'peirce secondary school', 'presbyterian high school', 'punggol secondary school',
#     'queenstown secondary school', 'queensway secondary school', 'raffles girls\' school (secondary)', 'raffles institution',
#     'regent secondary school', 'riverside secondary school', 'river valley high school', 'st. andrew\'s secondary school',
#     'st. patrick\'s school', 'school of science and technology, singapore', 'school of the arts, singapore', 'sembawang secondary school',
#     'sengkang secondary school', 'serangoon garden secondary school', 'serangoon secondary school', 'singapore chinese girls\' school',
#     'singapore sports school', 'springfield secondary school', 'st. anthony\'s canossian secondary school', 'st. gabriel\'s secondary school',
#     'st. hilda\'s secondary school', 'st. margaret\'s secondary school', 'st. joseph\'s institution', 'swiss cottage secondary school',
#     'tanglin secondary school', 'tampines secondary school', 'tanjong katong girls\' school', 'tanjong katong secondary school',
#     'temasek junior college', 'temasek secondary school', 'unity secondary school', 'victoria school',
#     'west spring secondary school', 'westwood secondary school', 'whitley secondary school', 'woodgrove secondary school',
#     'woodlands ring secondary school', 'woodlands secondary school', 'xinmin secondary school', 'yio chu kang secondary school',
#     'yishun secondary school', 'yishun town secondary school', 'yuan ching secondary school', 'yuhua secondary school',
#     'yusof ishak secondary school', 'yuying secondary school', 'zhenghua secondary school', 'zhonghua secondary school',
#     'san yu adventist school', 'madrasah aljunied al-islamiah', 'madrasah irsyad zuhri al-islamiah', 'madrasah al-arabiah al-islamiah',
#     'madrasah al-maarif al-islamiah', 'madrasah alsagoff al-arabiah', 'madrasah wak tanjong al-islamiah', 'crest secondary school',
#     'spectra secondary school'
# ])

# singapore_tertiary_institutions = set([
#     'national university of singapore', 'nanyang technological university', 'singapore management university',
#     'singapore university of technology and design', 'singapore institute of technology', 'singapore university of social sciences',
#     'singapore polytechnic', 'ngee ann polytechnic', 'temasek polytechnic', 'nanyang polytechnic', 'republic polytechnic',
#     'ite college central', 'ite college east', 'ite college west',
#     'kaplan singapore', 'james cook university singapore', 'psb academy', 'sim global education', 'management development institute of singapore',
#     'curtin singapore', 'erc institute', 'east asia institute of management', 'tmc academy', 'london school of business and finance singapore',
#     'lasalle college of the arts', 'nanyang academy of fine arts', 'digipen institute of technology singapore', 'insead asia campus', 's p jain school of global management',
#     'university of nevada las vegas singapore', 'ngee ann adelaide education center', 'temple university singapore', 'queen margaret university asia campus',
#     'tisch school of the arts', 'sorbonne-assas international law school', 'edhec risk institute', 'essec business school', 'university of chicago booth school of business',
#     'asia pacific centre for management leadership', 'auston institute', 'm.a.d. school', 'bmc international college', 'design technology institute',
#     'duke-nus medical school', 'german institute of science and technology', 'informatics academy', 'marketing institute of singapore',
#     'johns hopkins in singapore division of biomedical sciences', 'melior international college', 'national institute of education', 'stansfield college',
#     'singapore delft water alliance', 'university of the arts singapore', 'the university of newcastle', 'paris-panthéon-assas university', 'technical university of munich',
#     'singapore-eth centre', 'newcastle university', 'university of glasgow', 'the culinary institute of america', 'st. gallen institute of management in asia',
#     'ehl hospitality business school', 'amity global institute', 'bac college (singapore)', 'beacon international college', 'dimensions international college',
#     'nanyang institute of management', 'raffles college of higher education', 'sish institute', 'singapore raffles music college', 'singapore institute of management'
# ])


# # Singapore tertiary institutions (list or set)
# tertiary_institutions_names = [
#     'National University of Singapore',
#     'Nanyang Technological University',
#     'Singapore Management University',
#     'Singapore University of Technology and Design',
#     'Singapore Institute of Technology',
#     'Singapore University of Social Sciences',
#     'Singapore Polytechnic',
#     'Ngee Ann Polytechnic',
#     'Temasek Polytechnic',
#     'Nanyang Polytechnic',
#     'Republic Polytechnic',
#     'ITE College Central',
#     'ITE College East',
#     'ITE College West',
#     'Kaplan Singapore',
#     'James Cook University Singapore',
#     'PSB Academy',
#     'SIM Global Education',
#     'Management Development Institute of Singapore',
#     'Curtin Singapore',
#     'ERC Institute',
#     'East Asia Institute of Management',
#     'TMC Academy',
#     'London School of Business and Finance Singapore',
#     'LASALLE College of the Arts',
#     'Nanyang Academy of Fine Arts',
#     'DigiPen Institute of Technology Singapore',
#     'INSEAD Asia Campus',
#     'S P Jain School of Global Management',
#     'University of Nevada Las Vegas Singapore',
#     'Ngee Ann Adelaide Education Center',
#     'Temple University Singapore',
#     'Queen Margaret University Asia Campus',
#     'Tisch School of the Arts',
#     'Sorbonne-Assas International Law School',
#     'EDHEC Risk Institute',
#     'ESSEC Business School',
#     'University of Chicago Booth School of Business',
#     'Asia Pacific Centre for Management Leadership',
#     'Auston Institute',
#     'M.A.D. School',
#     'BMC International College',
#     'Design Technology Institute',
#     'Duke-NUS Medical School',
#     'German Institute of Science and Technology',
#     'Informatics Academy',
#     'Marketing Institute of Singapore',
#     'Johns Hopkins in Singapore Division of Biomedical Sciences',
#     'Melior International College',
#     'National Institute of Education',
#     'Stansfield College',
#     'Singapore Delft Water Alliance',
#     'University of the Arts Singapore',
#     'The University of Newcastle',
#     'Paris-Panthéon-Assas University',
#     'Technical University of Munich',
#     'Singapore-ETH Centre',
#     'Newcastle University',
#     'University of Glasgow',
#     'The Culinary Institute of America',
#     'St. Gallen Institute of Management in Asia',
#     'EHL Hospitality Business School',
#     'Amity Global Institute',
#     'BAC College (Singapore)',
#     'Beacon International College',
#     'DIMENSIONS International College',
#     'Nanyang Institute of Management',
#     'Raffles College of Higher Education',
#     'SISH Institute',
#     'Singapore Raffles Music College',
#     'Singapore Institute of Management'
# ]

# shopping_malls_names = [
#     '100 AM',
#     '111 Somerset',
#     '313@Somerset',
#     'AMK Hub',
#     'Alexandra Central',
#     'Anchorpoint',
#     'Aperia',
#     'Balestier Hill Shopping Centre',
#     'Bedok Mall',
#     'Bedok Point',
#     'Boon Lay Shopping Centre',
#     'Bugis Junction',
#     'Bugis+',
#     'Bukit Panjang Plaza',
#     'Bukit Timah Plaza',
#     'Canberra Plaza',
#     'Capitol Piazza',
#     'Cathay Cineleisure Orchard',
#     'Causeway Point',
#     'Century Square',
#     'Changi City Point',
#     'Chinatown Point',
#     'City Gate Mall',
#     'City Square Mall',
#     'Clarke Quay Central',
#     'Clementi Mall',
#     'Compass One',
#     'Eastpoint Mall',
#     'Far East Plaza',
#     'Funan',
#     'Gek Poh Shopping Centre',
#     'Grantral Mall',
#     'Great World',
#     'Greenridge Shopping Centre',
#     'Greenwich V',
#     'HDB Hub',
#     'HarbourFront Centre',
#     'HillV2',
#     'Holland Road Shopping Centre',
#     'Hougang 1',
#     'Hougang Green Shopping Mall',
#     'Hougang Mall',
#     'IMM',
#     'ION Orchard',
#     'Icon Village',
#     'JCube',
#     'Jewel Changi Airport',
#     'Joo Chiat Complex',
#     'Junction 8',
#     'Junction 10',
#     'Jurong Point',
#     'KINEX',
#     'Katong Square',
#     'Katong V',
#     'Keat Hong Shopping Centre',
#     'Le Quest Mall',
#     'Liang Court',
#     'Limbang Shopping Centre',
#     'Lot One',
#     'Lucky Plaza',
#     'Mandarin Gallery',
#     'Marina Bay Sands Shoppes',
#     'Marina Square',
#     'Midpoint Orchard',
#     'Millenia Walk',
#     'Mustafa Centre',
#     'NEX',
#     'Ngee Ann City',
#     'Northpoint City',
#     'Novena Square',
#     'Oasis Terraces',
#     'One Holland Village',
#     'One-North',
#     'Orchard Central',
#     'Orchard Gateway',
#     'Orchard Towers',
#     'Our Tampines Hub',
#     'Paya Lebar Quarter',
#     'Paya Lebar Square',
#     'Paragon',
#     'Parkway Parade',
#     'Pasir Ris Mall',
#     'Plaza Singapura',
#     'Poiz Centre',
#     'Punggol Plaza',
#     'Raffles City',
#     'Rivervale Mall',
#     'Rochester Mall',
#     'Sembawang Shopping Centre',
#     'Sengkang Grand Mall',
#     'Seletar Mall',
#     'Serangoon Plaza',
#     'Shaw House',
#     'Sim Lim Square',
#     'SingPost Centre',
#     'Square 2',
#     'Star Vista',
#     'Suntec City',
#     'Tampines 1',
#     'Tampines Mall',
#     'Tanglin Mall',
#     'Tanjong Pagar Centre',
#     'Tekka Centre',
#     'The Atrium@Orchard',
#     'The Centrepoint',
#     'The Poiz Centre',
#     'The Seletar Mall',
#     'The Shoppes at Marina Bay Sands',
#     'The South Beach',
#     'The Star Vista',
#     'Thomson Imperial Court',
#     'Thomson Plaza',
#     'Tiong Bahru Plaza',
#     'United Square',
#     'Upper Serangoon Shopping Centre',
#     'Velocity@Novena Square',
#     'VivoCity',
#     'Waterway Point',
#     'West Coast Plaza',
#     'West Mall',
#     'Westgate',
#     'White Sands',
#     'Wisma Atria',
#     'Woodlands Mart',
#     'YewTee Point',
#     'YewTee Square',
#     'Zhongshan Mall'
# ]

# recreational_areas_names = [
#     'Admiralty Park',
#     'Bedok Reservoir Park',
#     'Bishan-Ang Mo Kio Park',
#     'Bukit Timah Nature Reserve',
#     'Changi Beach Park',
#     'Coney Island Park',
#     'East Coast Park',
#     'Fort Canning Park',
#     'Jurong Lake Gardens',
#     'MacRitchie Reservoir Park',
#     'Merlion Park',
#     'Pasir Ris Park',
#     'Punggol Park',
#     'Singapore Botanic Gardens',
#     'Sungei Buloh Wetland Reserve',
#     'Tiong Bahru Park',
#     'West Coast Park',
#     'Yishun Park',
#     'Changi Beach',
#     'East Coast Beach',
#     'Pasir Ris Beach',
#     'Punggol Beach',
#     'Sembawang Beach',
#     'Siloso Beach',
#     'Palawan Beach',
#     'Tanjong Beach',
#     'Sentosa Beaches',
#     'Sentosa Beach',
#     'Sun Plaza Park',
#     'Telok Blangah Hill Park',
#     'Clementi Woods Park',
#     'Woodlands Town Garden',
#     'Bedok Town Park',
#     'Punggol Waterway Park',
#     'one-north Park',
#     'Sembawang Hot Spring Park',
#     'Henderson Waves Bridge',
#     'The Learning Forest',
#     'Kent Ridge Park',
#     'Windsor Nature Park',
#     'Mount Faber Park',
#     'Bukit Batok Town Park',
#     'Toa Payoh Town Park',
#     'Sengkang Riverside Park',
#     'Kallang Riverside Park'
# ]

# # =============== HELPER TO FETCH & FORMAT ===============
# def fetch_places_from_list(names_list, origin):
#     """Search predefined place names in Google Maps."""
#     results = []
#     for name in names_list:
#         place_result = gmaps.places(query=name + " Singapore")
#         if "results" in place_result and place_result["results"]:
#             place = place_result["results"][0]
#             loc = place["geometry"]["location"]
#             results.append((name, loc["lat"], loc["lng"]))
#     return results

# def top_nearest_from_list(name_coords, origin, top_n=3):
#     """Get top N nearest from a list of (name, lat, lng)."""
#     if not name_coords:
#         return []
#     batch_size = 25
#     all_results = []
#     for i in range(0, len(name_coords), batch_size):
#         batch = name_coords[i:i+batch_size]
#         destinations = [(lat, lng) for _, lat, lng in batch]
#         dist_result = gmaps.distance_matrix(origins=[origin], destinations=destinations)
#         for j, (name, lat, lng) in enumerate(batch):
#             elem = dist_result["rows"][0]["elements"][j]
#             if elem["status"] == "OK":
#                 dist_val = elem["distance"]["value"]
#                 dist_text = elem["distance"]["text"]
#                 all_results.append((name, dist_text, dist_val))
#     all_results.sort(key=lambda x: x[2])
#     return all_results[:top_n]

# def build_html(lat, lng):
#     origin = (lat, lng)
#     html_parts = []

#     # Shopping malls
#     malls = fetch_places_from_list(shopping_malls_names, origin)
#     top_malls = top_nearest_from_list(malls, origin)
#     html_parts.append("<h3>Shopping malls nearby:</h3>")
#     html_parts.append("<ul>" + "".join(f"<li>{n} – {d}</li>" for n, d, _ in top_malls) + "</ul>")

#     # MRT stations
#     places_result_mrt = gmaps.places_nearby(location=origin, type="subway_station", rank_by="distance")
#     top_mrt = places_result_mrt["results"][:3]
#     if top_mrt:
#         dests = [(s["geometry"]["location"]["lat"], s["geometry"]["location"]["lng"]) for s in top_mrt]
#         dist_result = gmaps.distance_matrix(origins=[origin], destinations=dests)
#         html_parts.append("<h3>MRT stations nearby:</h3><ul>")
#         for i, s in enumerate(top_mrt):
#             code = station_codes.get(s["name"].lower(), "Unknown")
#             name = f"{s['name']} ({code})"
#             dist_text = dist_result["rows"][0]["elements"][i]["distance"]["text"]
#             html_parts.append(f"<li>{name} – {dist_text}</li>")
#         html_parts.append("</ul>")

#     # Primary schools
#     places_result_primary = gmaps.places_nearby(location=origin, keyword="primary school", type="school", rank_by="distance")
#     filtered_primary = [s for s in places_result_primary["results"] if s["name"].lower() in moe_primary_schools][:3]
#     if filtered_primary:
#         dests = [(s["geometry"]["location"]["lat"], s["geometry"]["location"]["lng"]) for s in filtered_primary]
#         dist_result = gmaps.distance_matrix(origins=[origin], destinations=dests)
#         html_parts.append("<h3>Primary schools nearby:</h3><ul>")
#         for i, s in enumerate(filtered_primary):
#             dist_text = dist_result["rows"][0]["elements"][i]["distance"]["text"]
#             html_parts.append(f"<li>{s['name']} – {dist_text}</li>")
#         html_parts.append("</ul>")

#     # (Repeat similar for Secondary, International, Tertiary, Hospitals/Clinics, Recreational Areas)

#     return "\n".join(html_parts)

# # =============== AIRTABLE UPDATE ===============
# def update_amenities(record_id, html):
#     url = f"{BASE_URL}/{record_id}"
#     payload = {"fields": {"Amenities Nearby": html}}
#     r = requests.patch(url, headers=HEADERS, json=payload, timeout=30)
#     if r.status_code >= 400:
#         raise SystemExit(f"Update failed {r.status_code}: {r.text}")

# # =============== MAIN ===============
# def main():
#     offset = None
#     while True:
#         params = [
#             ("pageSize", "100"),
#             ("view", AIRTABLE_VIEW_ID),
#             ("fields[]", "Google Map Lat"),
#             ("fields[]", "Google Map Lng"),
#             ("fields[]", "Amenities Nearby"),
#             ("fields[]", "Development Name"),
#         ]
#         if offset:
#             params.append(("offset", offset))
#         r = requests.get(BASE_URL, headers=HEADERS, params=params, timeout=30)
#         if r.status_code >= 400:
#             raise SystemExit(f"Airtable {r.status_code}: {r.text}")
#         data = r.json()

#         for rec in data.get("records", []):
#             f = rec.get("fields", {})
#             lat = f.get("Google Map Lat")
#             lng = f.get("Google Map Lng")
#             amen = f.get("Amenities Nearby")

#             if isinstance(amen, str) and amen.strip():
#                 print(f"{lat} {lng} -> already filled")
#                 continue

#             try:
#                 lat_f = float(lat)
#                 lng_f = float(lng)
#             except (TypeError, ValueError):
#                 continue

#             html = build_html(lat_f, lng_f)
#             update_amenities(rec["id"], html)
#             print(f"{lat} {lng} -> updated now")

#         offset = data.get("offset")
#         if not offset:
#             break

# if __name__ == "__main__":
#     main()

# # does the work only through g maps
# # import time
# # import requests
# # from pathlib import Path

# # # =============== CONFIG (HARDCODED) ===============
# # # Airtable
# # AIRTABLE_API_KEY = "pat2WsZZK3mMRPkua.51d5ffef9db33b0b866b55870f74343ae70d132f2481f1af2de5456b5622bd50"
# # AIRTABLE_BASE_ID = "app79G4gcDC3l2f4g"
# # AIRTABLE_TABLE_ID = "tblLu03udJ2S5fptj"   # table ID (not name)
# # AIRTABLE_VIEW_ID  = "viwegaYlquPC7KgS5"   # view ID from the same table
# # BASE_URL = f"https://api.airtable.com/v0/{AIRTABLE_BASE_ID}/{AIRTABLE_TABLE_ID}"
# # HEADERS  = {"Authorization": f"Bearer {AIRTABLE_API_KEY}", "Content-Type": "application/json"}

# # # Google Places
# # GOOGLE_API_KEY = "AIzaSyAmHIhFcHWiB-uSnY7G-uqtLi2AjqONyyM"
# # RADIUS_METERS  = 5000
# # LIMIT_EACH     = 3
# # CATEGORIES = {
# #     "Shopping malls": ["shopping_mall"],
# #     "MRT/Train stations": ["subway_station", "train_station", "transit_station"],
# #     "Schools": ["school"],
# # }

# # # Optional: also save the generated HTML per record

# # # =============== PLACES HELPERS ===============
# # def haversine_km(lat1, lon1, lat2, lon2):
# #     from math import radians, sin, cos, asin, sqrt
# #     R=6371.0; dphi=radians(lat2-lat1); dlmb=radians(lon2-lon1)
# #     phi1,phi2=radians(lat1),radians(lat2)
# #     a=sin(dphi/2)**2+cos(phi1)*cos(phi2)*sin(dlmb/2)**2
# #     return 2*R*asin(sqrt(a))

# # def places_nearby(origin, type_, radius, limit):
# #     lat, lng = origin
# #     url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
# #     results, token = [], None

# #     while len(results) < limit:
# #         params = {"key": GOOGLE_API_KEY}
# #         if token:
# #             params["pagetoken"] = token
# #             time.sleep(2)  # required before using next_page_token
# #         else:
# #             params.update({"location": f"{lat},{lng}", "radius": radius, "type": type_})

# #         resp = requests.get(url, params=params, timeout=30).json()
# #         status = resp.get("status")

# #         if status == "OK":
# #             results.extend(resp.get("results", []))
# #             token = resp.get("next_page_token")
# #             if not token:
# #                 break
# #         elif status == "INVALID_REQUEST" and token:
# #             time.sleep(2)
# #             continue
# #         elif status == "ZERO_RESULTS":
# #             break
# #         else:
# #             raise SystemExit(f"Places error: {status}: {resp.get('error_message')}")

# #     return results[:limit]

# # def format_section(title, items, origin):
# #     lat0, lng0 = origin
# #     lines = []
# #     for r in items:
# #         name = r.get("name", "Unknown")
# #         vic  = r.get("vicinity", "")
# #         loc  = (r.get("geometry", {}).get("location", {}) or {})
# #         dist = haversine_km(lat0, lng0, loc.get("lat", lat0), loc.get("lng", lng0))
# #         lines.append(f'<li>{name} – {dist:.1f} km{f" ({vic})" if vic else ""}</li>')
# #     return f"<h3>{title} nearby:</h3>\n<ul>\n" + "\n".join(lines) + "\n</ul>"

# # def build_html(lat, lng):
# #     origin = (lat, lng)
# #     sections = []
# #     for title, types in CATEGORIES.items():
# #         if len(types) == 1:
# #             items = places_nearby(origin, types[0], RADIUS_METERS, LIMIT_EACH)
# #         else:
# #             raw = []
# #             for t in types:
# #                 raw += places_nearby(origin, t, RADIUS_METERS, LIMIT_EACH)
# #             # de‑dup by place_id, keep order
# #             seen, merged = set(), []
# #             for s in raw:
# #                 pid = s.get("place_id")
# #                 if pid and pid not in seen:
# #                     merged.append(s); seen.add(pid)
# #                 if len(merged) >= LIMIT_EACH:
# #                     break
# #             items = merged
# #         sections.append(format_section(title, items, origin))
# #     return "\n".join(sections)

# # # =============== AIRTABLE UPDATE ===============
# # def update_amenities(record_id: str, html: str):
# #     url = f"{BASE_URL}/{record_id}"
# #     payload = {"fields": {"Amenities Nearby": html}}
# #     r = requests.patch(url, headers=HEADERS, json=payload, timeout=30)
# #     if r.status_code >= 400:
# #         raise SystemExit(f"Update failed {r.status_code}: {r.text}")

# # # =============== MAIN ===============
# # def main():
# #     # iterate THROUGHOUT the whole view (no 10-record cap), using pagination via 'offset'
# #     offset = None
# #     while True:
# #         params = [
# #             ("pageSize", "100"),  # Airtable max per page
# #             ("view", AIRTABLE_VIEW_ID),
# #             ("fields[]", "Google Map Lat"),
# #             ("fields[]", "Google Map Lng"),
# #             ("fields[]", "Amenities Nearby"),
# #             ("fields[]", "Development Name"),
# #         ]
# #         if offset:
# #             params.append(("offset", offset))

# #         r = requests.get(BASE_URL, headers=HEADERS, params=params, timeout=30)
# #         if r.status_code >= 400:
# #             raise SystemExit(f"Airtable {r.status_code}: {r.text}")
# #         data = r.json()

# #         for rec in data.get("records", []):
# #             f    = rec.get("fields", {})
# #             lat  = f.get("Google Map Lat")
# #             lng  = f.get("Google Map Lng")
# #             amen = f.get("Amenities Nearby")

# #             # Already filled → print full values as requested
# #             if isinstance(amen, str) and amen.strip() != "":
# #                 print(f"{lat} {lng} {amen} -> already filled")
# #                 continue

# #             # Only proceed if both lat & lng exist and are valid numbers
# #             try:
# #                 lat_f = float(lat); lng_f = float(lng)
# #             except (TypeError, ValueError):
# #                 # skip if coordinates missing/invalid
# #                 continue

# #             html = build_html(lat_f, lng_f)

# #             # optional file output per record

# #             # update Airtable field
# #             update_amenities(rec["id"], html)

# #             # print as requested
# #             print(f"{lat} {lng} amen -> updated now")

# #         offset = data.get("offset")
# #         if not offset:
# #             break

# # if __name__ == "__main__":
# #     main()

# # # for 10 records
# # # import time
# # # import requests
# # # from pathlib import Path

# # # # =============== CONFIG (HARDCODED) ===============
# # # # Airtable
# # # AIRTABLE_API_KEY = "pat2WsZZK3mMRPkua.51d5ffef9db33b0b866b55870f74343ae70d132f2481f1af2de5456b5622bd50"
# # # AIRTABLE_BASE_ID = "app79G4gcDC3l2f4g"
# # # AIRTABLE_TABLE_ID = "tblLu03udJ2S5fptj"   # table ID (not name)
# # # AIRTABLE_VIEW_ID  = "viwegaYlquPC7KgS5"   # view ID from the same table
# # # BASE_URL = f"https://api.airtable.com/v0/{AIRTABLE_BASE_ID}/{AIRTABLE_TABLE_ID}"
# # # HEADERS  = {"Authorization": f"Bearer {AIRTABLE_API_KEY}", "Content-Type": "application/json"}

# # # # Google Places
# # # GOOGLE_API_KEY = "AIzaSyAmHIhFcHWiB-uSnY7G-uqtLi2AjqONyyM"
# # # RADIUS_METERS  = 5000
# # # LIMIT_EACH     = 3
# # # CATEGORIES = {
# # #     "Shopping malls": ["shopping_mall"],
# # #     "MRT/Train stations": ["subway_station", "train_station", "transit_station"],
# # #     "Schools": ["school"],
# # # }

# # # # Optional: also save the generated HTML per record
# # # OUT_DIR = Path("amenities_output")
# # # OUT_DIR.mkdir(exist_ok=True)

# # # # =============== PLACES HELPERS ===============
# # # def haversine_km(lat1, lon1, lat2, lon2):
# # #     from math import radians, sin, cos, asin, sqrt
# # #     R=6371.0; dphi=radians(lat2-lat1); dlmb=radians(lon2-lon1)
# # #     phi1,phi2=radians(lat1),radians(lat2)
# # #     a=sin(dphi/2)**2+cos(phi1)*cos(phi2)*sin(dlmb/2)**2
# # #     return 2*R*asin(sqrt(a))

# # # def places_nearby(origin, type_, radius, limit):
# # #     lat, lng = origin
# # #     url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
# # #     results, token = [], None

# # #     while len(results) < limit:
# # #         params = {"key": GOOGLE_API_KEY}
# # #         if token:
# # #             params["pagetoken"] = token
# # #             time.sleep(2)  # required before using next_page_token
# # #         else:
# # #             params.update({"location": f"{lat},{lng}", "radius": radius, "type": type_})

# # #         resp = requests.get(url, params=params, timeout=30).json()
# # #         status = resp.get("status")

# # #         if status == "OK":
# # #             results.extend(resp.get("results", []))
# # #             token = resp.get("next_page_token")
# # #             if not token:
# # #                 break
# # #         elif status == "INVALID_REQUEST" and token:
# # #             time.sleep(2)
# # #             continue
# # #         elif status == "ZERO_RESULTS":
# # #             break
# # #         else:
# # #             raise SystemExit(f"Places error: {status}: {resp.get('error_message')}")

# # #     return results[:limit]

# # # def format_section(title, items, origin):
# # #     lat0, lng0 = origin
# # #     lines = []
# # #     for r in items:
# # #         name = r.get("name", "Unknown")
# # #         vic  = r.get("vicinity", "")
# # #         loc  = (r.get("geometry", {}).get("location", {}) or {})
# # #         dist = haversine_km(lat0, lng0, loc.get("lat", lat0), loc.get("lng", lng0))
# # #         lines.append(f'<li>{name} – {dist:.1f} km{f" ({vic})" if vic else ""}</li>')
# # #     return f"<h3>{title} nearby:</h3>\n<ul>\n" + "\n".join(lines) + "\n</ul>"

# # # def build_html(lat, lng):
# # #     origin = (lat, lng)
# # #     sections = []
# # #     for title, types in CATEGORIES.items():
# # #         if len(types) == 1:
# # #             items = places_nearby(origin, types[0], RADIUS_METERS, LIMIT_EACH)
# # #         else:
# # #             raw = []
# # #             for t in types:
# # #                 raw += places_nearby(origin, t, RADIUS_METERS, LIMIT_EACH)
# # #             # de‑dup by place_id, keep order
# # #             seen, merged = set(), []
# # #             for s in raw:
# # #                 pid = s.get("place_id")
# # #                 if pid and pid not in seen:
# # #                     merged.append(s); seen.add(pid)
# # #                 if len(merged) >= LIMIT_EACH:
# # #                     break
# # #             items = merged
# # #         sections.append(format_section(title, items, origin))
# # #     return "\n".join(sections)

# # # # =============== AIRTABLE UPDATE ===============
# # # def update_amenities(record_id: str, html: str):
# # #     url = f"{BASE_URL}/{record_id}"
# # #     payload = {"fields": {"Amenities Nearby": html}}
# # #     r = requests.patch(url, headers=HEADERS, json=payload, timeout=30)
# # #     if r.status_code >= 400:
# # #         raise SystemExit(f"Update failed {r.status_code}: {r.text}")

# # # # =============== MAIN ===============
# # # def main():
# # #     # fetch ONLY the first 10 records from the top of the view
# # #     params = [
# # #         ("pageSize", "10"),
# # #         ("view", AIRTABLE_VIEW_ID),
# # #         ("fields[]", "Google Map Lat"),
# # #         ("fields[]", "Google Map Lng"),
# # #         ("fields[]", "Amenities Nearby"),
# # #         ("fields[]", "Development Name"),
# # #     ]
# # #     r = requests.get(BASE_URL, headers=HEADERS, params=params, timeout=30)
# # #     if r.status_code >= 400:
# # #         raise SystemExit(f"Airtable {r.status_code}: {r.text}")
# # #     data = r.json()

# # #     for rec in data.get("records", []):
# # #         f    = rec.get("fields", {})
# # #         lat  = f.get("Google Map Lat")
# # #         lng  = f.get("Google Map Lng")
# # #         amen = f.get("Amenities Nearby")

# # #         # If already filled → print full values as requested
# # #         if isinstance(amen, str) and amen.strip() != "":
# # #             print(f"{lat} {lng} {amen} -> already filled")
# # #             continue

# # #         # Only proceed if both lat & lng exist and are valid numbers
# # #         try:
# # #             lat_f = float(lat); lng_f = float(lng)
# # #         except (TypeError, ValueError):
# # #             # skip if coordinates missing/invalid
# # #             continue

# # #         html = build_html(lat_f, lng_f)

# # #         # optional file output per record
# # #         out = OUT_DIR / f"{rec['id']}.html"
# # #         out.write_text(html, encoding="utf-8")

# # #         # update Airtable field
# # #         update_amenities(rec["id"], html)

# # #         # print as requested
# # #         print(f"{lat} {lng} amen -> updated now")

# # # if __name__ == "__main__":
# # #     main()

# # # # import os, time, requests
# # # # from pathlib import Path
# # # # from urllib.parse import quote

# # # # # ---- Airtable (hardcoded) ----
# # # # AIRTABLE_API_KEY = "pat2WsZZK3mMRPkua.51d5ffef9db33b0b866b55870f74343ae70d132f2481f1af2de5456b5622bd50"
# # # # AIRTABLE_BASE_ID = "app79G4gcDC3l2f4g"
# # # # AIRTABLE_TABLE_ID = "tblLu03udJ2S5fptj"
# # # # AIRTABLE_VIEW_ID = "viwegaYlquPC7KgS5"
# # # # AIRTABLE_FIELDS = ["Google Map Lat", "Google Map Lng", "Development Name", "Amenities Nearby"]

# # # # BASE_URL = f"https://api.airtable.com/v0/{AIRTABLE_BASE_ID}/{AIRTABLE_TABLE_ID}"
# # # # HEADERS  = {
# # # #     "Authorization": f"Bearer {AIRTABLE_API_KEY}",
# # # #     "Content-Type": "application/json",
# # # # }

# # # # # ---- Google Places ----
# # # # GOOGLE_API_KEY = "AIzaSyAmHIhFcHWiB-uSnY7G-uqtLi2AjqONyyM"
# # # # RADIUS_METERS, LIMIT_EACH = 5000, 3
# # # # CATEGORIES = {
# # # #     "Shopping malls": ["shopping_mall"],
# # # #     "MRT/Train stations": ["subway_station", "train_station", "transit_station"],
# # # #     "Schools": ["school"],
# # # # }

# # # # OUT_DIR = Path("amenities_output"); OUT_DIR.mkdir(exist_ok=True)

# # # # # ---------- Airtable ----------
# # # # def airtable_records(limit=2):
# # # #     picked, offset = [], None
# # # #     while len(picked) < limit:
# # # #         params = [("pageSize","100"), ("view", AIRTABLE_VIEW_ID)]
# # # #         for f in AIRTABLE_FIELDS: params.append(("fields[]", f))
# # # #         if offset: params.append(("offset", offset))
# # # #         r = requests.get(BASE_URL, headers=HEADERS, params=params, timeout=30)
# # # #         if r.status_code >= 400:
# # # #             raise SystemExit(f"Airtable {r.status_code}: {r.text}")
# # # #         data = r.json()
# # # #         for rec in data.get("records", []):
# # # #             fi = rec.get("fields", {})
# # # #             # Skip if "Amenities Nearby" is already filled
# # # #             if fi.get("Amenities Nearby"):
# # # #                 continue
# # # #             try:
# # # #                 lat = float(fi.get("Google Map Lat"))
# # # #                 lng = float(fi.get("Google Map Lng"))
# # # #             except (TypeError, ValueError):
# # # #                 continue
# # # #             picked.append({
# # # #                 "id": rec["id"],
# # # #                 "name": fi.get("Development Name") or rec["id"],
# # # #                 "lat": lat, "lng": lng,
# # # #             })
# # # #             if len(picked) >= limit:
# # # #                 break
# # # #         offset = data.get("offset")
# # # #         if not offset:
# # # #             break
# # # #     return picked

# # # # def update_amenities(record_id: str, html: str):
# # # #     url = f"{BASE_URL}/{record_id}"
# # # #     payload = {"fields": {"Amenities Nearby": html}}
# # # #     r = requests.patch(url, headers=HEADERS, json=payload, timeout=30)
# # # #     if r.status_code >= 400:
# # # #         raise SystemExit(f"Update failed {r.status_code}: {r.text}")
# # # #     return r.json()

# # # # # ---------- Places ----------
# # # # def haversine_km(lat1, lon1, lat2, lon2):
# # # #     from math import radians, sin, cos, asin, sqrt
# # # #     R=6371.0; dphi=radians(lat2-lat1); dlmb=radians(lon2-lon1)
# # # #     phi1,phi2=radians(lat1),radians(lat2)
# # # #     a=sin(dphi/2)**2+cos(phi1)*cos(phi2)*sin(dlmb/2)**2
# # # #     return 2*R*asin(sqrt(a))

# # # # def places_nearby(origin, type_, radius, limit):
# # # #     lat,lng = origin
# # # #     url="https://maps.googleapis.com/maps/api/place/nearbysearch/json"
# # # #     params={"location": f"{lat},{lng}", "radius": radius, "type": type_, "key": GOOGLE_API_KEY}
# # # #     results, token = [], None
# # # #     while len(results) < limit:
# # # #         resp = requests.get(url, params=params if not token else {"pagetoken": token, "key": GOOGLE_API_KEY}, timeout=30).json()
# # # #         status = resp.get("status")
# # # #         if status not in ("OK","ZERO_RESULTS"):
# # # #             if status == "INVALID_REQUEST" and resp.get("next_page_token"):
# # # #                 time.sleep(2); continue
# # # #             raise SystemExit(f"Places error: {status}: {resp.get('error_message')}")
# # # #         results.extend(resp.get("results", []))
# # # #         token = resp.get("next_page_token")
# # # #         if not token: break
# # # #         time.sleep(2)
# # # #     return results[:limit]

# # # # def format_section(title, items, origin):
# # # #     lat0,lng0 = origin
# # # #     lines=[]
# # # #     for r in items:
# # # #         name = r.get("name","Unknown")
# # # #         vic  = r.get("vicinity","")
# # # #         loc  = (r.get("geometry",{}).get("location",{}) or {})
# # # #         dist = haversine_km(lat0,lng0,loc.get("lat",lat0),loc.get("lng",lng0))
# # # #         lines.append(f'<li>{name} – {dist:.1f} km{f" ({vic})" if vic else ""}</li>')
# # # #     return f"<h3>{title} nearby:</h3>\n<ul>\n" + "\n".join(lines) + "\n</ul>"

# # # # def build_html(lat, lng):
# # # #     origin=(lat,lng); sections=[]
# # # #     for title, types in CATEGORIES.items():
# # # #         if len(types)==1:
# # # #             items = places_nearby(origin, types[0], RADIUS_METERS, LIMIT_EACH)
# # # #         else:
# # # #             raw=[]; seen=set(); merged=[]
# # # #             for t in types: raw += places_nearby(origin, t, RADIUS_METERS, LIMIT_EACH)
# # # #             for s in raw:
# # # #                 pid=s.get("place_id")
# # # #                 if pid and pid not in seen:
# # # #                     merged.append(s); seen.add(pid)
# # # #                 if len(merged)>=LIMIT_EACH: break
# # # #             items=merged
# # # #         sections.append(format_section(title, items, origin))
# # # #     return "\n".join(sections)

# # # # # ---------- main ----------
# # # # def main():
# # # #     props = airtable_records(limit=2)
# # # #     if not props:
# # # #         print("No properties to process.")
# # # #         return
# # # #     for p in props:
# # # #         html = build_html(p["lat"], p["lng"])
# # # #         out = OUT_DIR / f"{p['id']}.html"
# # # #         out.write_text(html, encoding="utf-8")
# # # #         update_amenities(p["id"], html)
# # # #         print(f"[OK] {p['name']} -> updated 'Amenities Nearby' and wrote {out}")
# # # #     print(f"Done. Output folder: {OUT_DIR.resolve()}")

# # # # if __name__ == "__main__":
# # # #     main()

# # # # # import os, time, requests
# # # # # from pathlib import Path

# # # # # # ---- Airtable ----
# # # # # AIRTABLE_API_KEY = "pat2WsZZK3mMRPkua.51d5ffef9db33b0b866b55870f74343ae70d132f2481f1af2de5456b5622bd50"
# # # # # AIRTABLE_BASE_ID = "app79G4gcDC3l2f4g"
# # # # # AIRTABLE_TABLE_ID = "tblLu03udJ2S5fptj"   # <-- use ID, not name
# # # # # AIRTABLE_VIEW_ID = "viwegaYlquPC7KgS5"    # remove if it’s not from this table
# # # # # AIRTABLE_FIELDS = ["Google Map Lat", "Google Map Lng", "Development Name"]

# # # # # BASE_URL = f"https://api.airtable.com/v0/{AIRTABLE_BASE_ID}/{AIRTABLE_TABLE_ID}"
# # # # # HEADERS  = {"Authorization": f"Bearer {AIRTABLE_API_KEY}"}

# # # # # # ---- Google Places ----
# # # # # GOOGLE_API_KEY = "AIzaSyAmHIhFcHWiB-uSnY7G-uqtLi2AjqONyyM"
# # # # # RADIUS_METERS, LIMIT_EACH = 5000, 3
# # # # # CATEGORIES = {
# # # # #     "Shopping malls": ["shopping_mall"],
# # # # #     "MRT/Train stations": ["subway_station", "train_station", "transit_station"],
# # # # #     "Schools": ["school"],
# # # # # }
# # # # # OUT_DIR = Path("amenities_output"); OUT_DIR.mkdir(exist_ok=True)

# # # # # def airtable_records(limit=2):
# # # # #     picked, offset = [], None
# # # # #     while len(picked) < limit:
# # # # #         params = [("pageSize","100"), ("view", AIRTABLE_VIEW_ID)]
# # # # #         for f in AIRTABLE_FIELDS: params.append(("fields[]", f))
# # # # #         if offset: params.append(("offset", offset))
# # # # #         r = requests.get(BASE_URL, headers=HEADERS, params=params, timeout=30)
# # # # #         if r.status_code >= 400:
# # # # #             raise SystemExit(f"Airtable {r.status_code}: {r.text}")
# # # # #         data = r.json()
# # # # #         for rec in data.get("records", []):
# # # # #             fi = rec.get("fields", {})
# # # # #             try:
# # # # #                 lat = float(fi.get("Google Map Lat"))
# # # # #                 lng = float(fi.get("Google Map Lng"))
# # # # #             except (TypeError, ValueError):
# # # # #                 continue
# # # # #             picked.append({"id": rec["id"], "name": fi.get("Development Name") or rec["id"], "lat": lat, "lng": lng})
# # # # #             if len(picked) >= limit: break
# # # # #         offset = data.get("offset")
# # # # #         if not offset: break
# # # # #     return picked

# # # # # def haversine_km(lat1, lon1, lat2, lon2):
# # # # #     from math import radians, sin, cos, asin, sqrt
# # # # #     R=6371.0; dphi=radians(lat2-lat1); dlmb=radians(lon2-lon1)
# # # # #     phi1,phi2=radians(lat1),radians(lat2)
# # # # #     a=sin(dphi/2)**2+cos(phi1)*cos(phi2)*sin(dlmb/2)**2
# # # # #     return 2*R*asin(sqrt(a))

# # # # # def places_nearby(origin, type_, radius, limit):
# # # # #     lat,lng = origin
# # # # #     url="https://maps.googleapis.com/maps/api/place/nearbysearch/json"
# # # # #     params={"location": f"{lat},{lng}", "radius": radius, "type": type_, "key": GOOGLE_API_KEY}
# # # # #     results, token = [], None
# # # # #     while len(results) < limit:
# # # # #         resp = requests.get(url, params=params if not token else {"pagetoken": token, "key": GOOGLE_API_KEY}, timeout=30).json()
# # # # #         status = resp.get("status")
# # # # #         if status not in ("OK","ZERO_RESULTS"):
# # # # #             if status == "INVALID_REQUEST" and resp.get("next_page_token"):
# # # # #                 time.sleep(2); continue
# # # # #             raise SystemExit(f"Places error: {status}: {resp.get('error_message')}")
# # # # #         results.extend(resp.get("results", []))
# # # # #         token = resp.get("next_page_token")
# # # # #         if not token: break
# # # # #         time.sleep(2)
# # # # #     return results[:limit]

# # # # # def format_section(title, items, origin):
# # # # #     lat0,lng0 = origin
# # # # #     lines=[]
# # # # #     for r in items:
# # # # #         name = r.get("name","Unknown")
# # # # #         vic  = r.get("vicinity","")
# # # # #         loc  = (r.get("geometry",{}).get("location",{}) or {})
# # # # #         dist = haversine_km(lat0,lng0,loc.get("lat",lat0),loc.get("lng",lng0))
# # # # #         lines.append(f'<li>{name} – {dist:.1f} km{f" ({vic})" if vic else ""}</li>')
# # # # #     return f"<h3>{title} nearby:</h3>\n<ul>\n" + "\n".join(lines) + "\n</ul>"

# # # # # def build_html(lat, lng):
# # # # #     origin=(lat,lng); sections=[]
# # # # #     for title, types in CATEGORIES.items():
# # # # #         if len(types)==1:
# # # # #             items = places_nearby(origin, types[0], RADIUS_METERS, LIMIT_EACH)
# # # # #         else:
# # # # #             raw=[]; seen=set(); merged=[]
# # # # #             for t in types: raw += places_nearby(origin, t, RADIUS_METERS, LIMIT_EACH)
# # # # #             for s in raw:
# # # # #                 pid=s.get("place_id")
# # # # #                 if pid and pid not in seen:
# # # # #                     merged.append(s); seen.add(pid)
# # # # #                 if len(merged)>=LIMIT_EACH: break
# # # # #             items=merged
# # # # #         sections.append(format_section(title, items, origin))
# # # # #     return "\n".join(sections)

# # # # # def main():
# # # # #     props = airtable_records(limit=2)
# # # # #     if not props: raise SystemExit("No properties with lat/lng found.")
# # # # #     for p in props:
# # # # #         html = build_html(p["lat"], p["lng"])
# # # # #         out = OUT_DIR / f"{p['id']}.html"
# # # # #         out.write_text(html, encoding="utf-8")
# # # # #         print(f"[OK] {p['name']} -> {out} ({len(html)} chars)")
# # # # #     print(f"Done. Output: {OUT_DIR.resolve()}")

# # # # # if __name__ == "__main__":
# # # # #     main()

# # # # # # import os, time, math, requests
# # # # # # from pathlib import Path
# # # # # # from urllib.parse import quote

# # # # # # # ---- Airtable config ----
# # # # # # AIRTABLE_API_KEY = "pat2WsZZK3mMRPkua.51d5ffef9db33b0b866b55870f74343ae70d132f2481f1af2de5456b5622bd50"
# # # # # # AIRTABLE_BASE_ID = "app79G4gcDC3l2f4g"
# # # # # # AIRTABLE_TABLE_NAME = "Property Listing"
# # # # # # AIRTABLE_TABLE_ID = "tblLu03udJ2S5fptj"  
# # # # # # AIRTABLE_VIEW_ID = "viwegaYlquPC7KgS5"
# # # # # # AIRTABLE_FIELDS = ["Google Map Lat", "Google Map Lng", "Name"]  # adjust "Name" if your field differs

# # # # # # # ---- Google Places config ----
# # # # # # GOOGLE_API_KEY = "AIzaSyAmHIhFcHWiB-uSnY7G-uqtLi2AjqONyyM"
# # # # # # RADIUS_METERS = 5000
# # # # # # LIMIT_EACH = 3
# # # # # # CATEGORIES = {
# # # # # #     "Shopping malls": ["shopping_mall"],
# # # # # #     "MRT/Train stations": ["subway_station", "train_station", "transit_station"],
# # # # # #     "Schools": ["school"],
# # # # # # }

# # # # # # OUT_DIR = Path("amenities_output"); OUT_DIR.mkdir(exist_ok=True)

# # # # # # # ---- Airtable helpers ----
# # # # # # def airtable_records(limit=2):
# # # # # #     base_url = f"https://api.airtable.com/v0/{AIRTABLE_BASE_ID}/{quote(AIRTABLE_TABLE_NAME)}"
# # # # # #     headers = {"Authorization": f"Bearer {AIRTABLE_API_KEY}"}
# # # # # #     picked, offset = [], None
# # # # # #     while len(picked) < limit:
# # # # # #         params = [("pageSize", "100"), ("view", AIRTABLE_VIEW_ID)]
# # # # # #         for f in AIRTABLE_FIELDS: params.append(("fields[]", f))
# # # # # #         if offset: params.append(("offset", offset))
# # # # # #         r = requests.get(base_url, headers=headers, params=params, timeout=30); r.raise_for_status()
# # # # # #         data = r.json()
# # # # # #         for rec in data.get("records", []):
# # # # # #             fields = rec.get("fields", {})
# # # # # #             lat, lng = fields.get("Google Map Lat"), fields.get("Google Map Lng")
# # # # # #             if lat is None or lng is None: continue
# # # # # #             picked.append({
# # # # # #                 "id": rec.get("id"),
# # # # # #                 "name": fields.get("Name") or rec.get("id"),
# # # # # #                 "lat": float(lat), "lng": float(lng)
# # # # # #             })
# # # # # #             if len(picked) >= limit: break
# # # # # #         offset = data.get("offset")
# # # # # #         if not offset: break
# # # # # #     return picked

# # # # # # # ---- Places helpers ----
# # # # # # def haversine_km(lat1, lon1, lat2, lon2):
# # # # # #     R=6371.0; from math import radians,sin,cos,asin,sqrt
# # # # # #     dphi=radians(lat2-lat1); dlmb=radians(lon2-lon1)
# # # # # #     phi1,phi2=radians(lat1),radians(lat2)
# # # # # #     a=sin(dphi/2)**2+cos(phi1)*cos(phi2)*sin(dlmb/2)**2
# # # # # #     return 2*R*asin(sqrt(a))

# # # # # # def places_nearby(origin, type_, radius, limit):
# # # # # #     lat, lng = origin
# # # # # #     url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
# # # # # #     params = {"location": f"{lat},{lng}", "radius": radius, "type": type_, "key": GOOGLE_API_KEY}
# # # # # #     results, token = [], None
# # # # # #     while len(results) < limit:
# # # # # #         if token:
# # # # # #             time.sleep(2)  # Google requires a short delay before using next_page_token
# # # # # #             resp = requests.get(url, params={"pagetoken": token, "key": GOOGLE_API_KEY}, timeout=30).json()
# # # # # #         else:
# # # # # #             resp = requests.get(url, params=params, timeout=30).json()
# # # # # #         results.extend(resp.get("results", []))
# # # # # #         token = resp.get("next_page_token")
# # # # # #         if not token: break
# # # # # #     return results[:limit]

# # # # # # def format_section(title, items, origin):
# # # # # #     lat0, lng0 = origin
# # # # # #     lines=[]
# # # # # #     for r in items:
# # # # # #         name = r.get("name","Unknown")
# # # # # #         vicinity = r.get("vicinity","")
# # # # # #         loc = (r.get("geometry",{}).get("location",{}) or {})
# # # # # #         dist = haversine_km(lat0,lng0,loc.get("lat",lat0),loc.get("lng",lng0))
# # # # # #         lines.append(f'<li>{name} – {dist:.1f} km{f" ({vicinity})" if vicinity else ""}</li>')
# # # # # #     return f"<h3>{title} nearby:</h3>\n<ul>\n" + "\n".join(lines) + "\n</ul>"

# # # # # # def build_html(lat, lng, radius=RADIUS_METERS, limit=LIMIT_EACH):
# # # # # #     origin=(lat,lng)
# # # # # #     sections=[]
# # # # # #     # merged station types with de-dup by place_id
# # # # # #     for title, types in CATEGORIES.items():
# # # # # #         if len(types)==1:
# # # # # #             items = places_nearby(origin, types[0], radius, limit)
# # # # # #         else:
# # # # # #             raw=[]; seen=set(); merged=[]
# # # # # #             for t in types:
# # # # # #                 raw += places_nearby(origin, t, radius, limit)
# # # # # #             for s in raw:
# # # # # #                 pid=s.get("place_id")
# # # # # #                 if pid and pid not in seen:
# # # # # #                     merged.append(s); seen.add(pid)
# # # # # #                 if len(merged)>=limit: break
# # # # # #             items=merged
# # # # # #         sections.append(format_section(title, items, origin))
# # # # # #     return "\n".join(sections)

# # # # # # # ---- main ----
# # # # # # def main():
# # # # # #     if not GOOGLE_API_KEY or GOOGLE_API_KEY == "PASTE_GOOGLE_API_KEY_HERE":
# # # # # #         raise SystemExit("Set GOOGLE_API_KEY env var or edit the script with your key.")
# # # # # #     props = airtable_records(limit=2)
# # # # # #     if not props:
# # # # # #         raise SystemExit("No properties with lat/lng found.")
# # # # # #     for p in props:
# # # # # #         html = build_html(p["lat"], p["lng"])
# # # # # #         out_path = OUT_DIR / f"{p['id']}.html"
# # # # # #         out_path.write_text(html, encoding="utf-8")
# # # # # #         print(f"[OK] {p['name']} -> {out_path} ({len(html)} chars)")
# # # # # #     print(f"Done. Output folder: {OUT_DIR.resolve()}")

# # # # # # if __name__ == "__main__":
# # # # # #     main()

# # # # # # # import requests
# # # # # # # from urllib.parse import quote

# # # # # # # AIRTABLE_API_KEY = "pat2WsZZK3mMRPkua.51d5ffef9db33b0b866b55870f74343ae70d132f2481f1af2de5456b5622bd50"
# # # # # # # AIRTABLE_BASE_ID = "app79G4gcDC3l2f4g"
# # # # # # # AIRTABLE_TABLE_NAME = "Property Listing"   # or use table ID
# # # # # # # AIRTABLE_VIEW_ID = "viwegaYlquPC7KgS5"     # optional

# # # # # # # BASE_URL = f"https://api.airtable.com/v0/{AIRTABLE_BASE_ID}/{quote(AIRTABLE_TABLE_NAME)}"
# # # # # # # HEADERS = {"Authorization": f"Bearer {AIRTABLE_API_KEY}"}
# # # # # # # FIELDS = ["Google Map Lat", "Google Map Lng", "Amenities Nearby"]

# # # # # # # def fetch_records():
# # # # # # #     offset = None
# # # # # # #     while True:
# # # # # # #         params = [("pageSize", "100"), ("view", AIRTABLE_VIEW_ID)]
# # # # # # #         for f in FIELDS:
# # # # # # #             params.append(("fields[]", f))
# # # # # # #         if offset:
# # # # # # #             params.append(("offset", offset))
# # # # # # #         r = requests.get(BASE_URL, headers=HEADERS, params=params, timeout=30)
# # # # # # #         r.raise_for_status()
# # # # # # #         data = r.json()
# # # # # # #         for rec in data.get("records", []):
# # # # # # #             yield rec.get("fields", {})
# # # # # # #         offset = data.get("offset")
# # # # # # #         if not offset:
# # # # # # #             break

# # # # # # # if __name__ == "__main__":
# # # # # # #     for f in fetch_records():
# # # # # # #         lat = f.get("Google Map Lat")
# # # # # # #         lng = f.get("Google Map Lng")
# # # # # # #         amenities = f.get("Amenities Nearby")
# # # # # # #         print(f"Lat: {lat} | Lng: {lng} | Amenities Nearby: {amenities}")

# # # # # # # # from apify import Actor
# # # # # # # # from pyairtable import Table
# # # # # # # # import googlemaps, math

# # # # # # # # # ====== Airtable config (you can keep hardcoded or override via Actor input) ======
# # # # # # # # AIRTABLE_API_KEY = "pat2WsZZK3mMRPkua.51d5ffef9db33b0b866b55870f74343ae70d132f2481f1af2de5456b5622bd50"
# # # # # # # # AIRTABLE_BASE_ID = "app79G4gcDC3l2f4g"
# # # # # # # # AIRTABLE_TABLE_NAME = "Property Listing"   # you can also use Table ID instead of name
# # # # # # # # AIRTABLE_VIEW_ID = "viwegaYlquPC7KgS5"     # optional: restrict to one view

# # # # # # # # # ====== Google config (override in input if you like) ======
# # # # # # # # GOOGLE_API_KEY = "AIzaSyAmHIhFcHWiB-uSnY7G-uqtLi2AjqONyyM"
# # # # # # # # RADIUS_METERS_DEFAULT = 5000
# # # # # # # # LIMIT_EACH_DEFAULT = 3

# # # # # # # # # ---------- helpers ----------
# # # # # # # # def haversine_km(lat1, lon1, lat2, lon2) -> float:
# # # # # # # #     R = 6371.0
# # # # # # # #     phi1, phi2 = math.radians(lat1), math.radians(lat2)
# # # # # # # #     dphi = math.radians(lat2 - lat1)
# # # # # # # #     dlmb = math.radians(lon2 - lon1)
# # # # # # # #     a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlmb/2)**2
# # # # # # # #     return 2 * R * math.asin(math.sqrt(a))

# # # # # # # # def places_nearby(client, origin, type_, radius, limit):
# # # # # # # #     lat, lng = origin
# # # # # # # #     results, token = [], None
# # # # # # # #     while len(results) < limit:
# # # # # # # #         resp = client.places_nearby(location=(lat, lng), radius=radius, type=type_, page_token=token)
# # # # # # # #         results.extend(resp.get("results", []))
# # # # # # # #         token = resp.get("next_page_token")
# # # # # # # #         if not token:
# # # # # # # #             break
# # # # # # # #     return results[:limit]

# # # # # # # # def format_items_text(items, origin):
# # # # # # # #     lat0, lng0 = origin
# # # # # # # #     lines = []
# # # # # # # #     for r in items:
# # # # # # # #         name = r.get("name", "Unknown")
# # # # # # # #         vicinity = r.get("vicinity", "")
# # # # # # # #         loc = r.get("geometry", {}).get("location", {})
# # # # # # # #         dist = haversine_km(lat0, lng0, loc.get("lat", lat0), loc.get("lng", lng0))
# # # # # # # #         lines.append(f"- {name} – {dist:.1f} km away{(' ('+vicinity+')') if vicinity else ''}")
# # # # # # # #     return "\n".join(lines) if lines else "(none)"

# # # # # # # # async def main():
# # # # # # # #     await Actor.init()
# # # # # # # #     inp = await Actor.get_input() or {}

# # # # # # # #     # Allow overrides from input if you want (optional)
# # # # # # # #     airtable_api_key = inp.get("airtableApiKey", AIRTABLE_API_KEY)
# # # # # # # #     base_id = inp.get("baseId", AIRTABLE_BASE_ID)
# # # # # # # #     table_name = inp.get("tableName", AIRTABLE_TABLE_NAME)
# # # # # # # #     view_id = inp.get("viewId", AIRTABLE_VIEW_ID)

# # # # # # # #     google_api_key = inp.get("googleApiKey", GOOGLE_API_KEY)
# # # # # # # #     radius_m = int(inp.get("radiusMeters", RADIUS_METERS_DEFAULT))
# # # # # # # #     limit_each = int(inp.get("limitEach", LIMIT_EACH_DEFAULT))

# # # # # # # #     # Field names in Airtable
# # # # # # # #     COL_LAT = inp.get("colLat", "Google Map Lat")
# # # # # # # #     COL_LNG = inp.get("colLng", "Google Map Lng")
# # # # # # # #     NAME_FIELD = inp.get("nameField", "Project Name")  # optional; will fall back to record ID

# # # # # # # #     # Init clients
# # # # # # # #     table = Table(airtable_api_key, base_id, table_name)
# # # # # # # #     gmaps_client = googlemaps.Client(key=google_api_key)

# # # # # # # #     # Iterate rows (optionally within a view)
# # # # # # # #     iterator = table.iterate(view=view_id) if view_id else table.iterate()

# # # # # # # #     processed = 0
# # # # # # # #     for rec in iterator:
# # # # # # # #         fields = rec.get("fields", {})
# # # # # # # #         lat, lng = fields.get(COL_LAT), fields.get(COL_LNG)
# # # # # # # #         if lat in (None, "") or lng in (None, ""):
# # # # # # # #             continue

# # # # # # # #         try:
# # # # # # # #             lat, lng = float(lat), float(lng)
# # # # # # # #         except Exception:
# # # # # # # #             continue

# # # # # # # #         origin = (lat, lng)

# # # # # # # #         # Fetch places
# # # # # # # #         schools = places_nearby(gmaps_client, origin, "school", radius_m, limit_each)

# # # # # # # #         stations_raw = []
# # # # # # # #         for t in ["subway_station", "train_station", "transit_station"]:
# # # # # # # #             stations_raw += places_nearby(gmaps_client, origin, t, radius_m, limit_each)
# # # # # # # #         # dedupe stations by place_id
# # # # # # # #         seen, stations = set(), []
# # # # # # # #         for s in stations_raw:
# # # # # # # #             pid = s.get("place_id")
# # # # # # # #             if pid and pid not in seen:
# # # # # # # #                 stations.append(s); seen.add(pid)
# # # # # # # #             if len(stations) >= limit_each:
# # # # # # # #                 break

# # # # # # # #         malls = places_nearby(gmaps_client, origin, "shopping_mall", radius_m, limit_each)

# # # # # # # #         # ----- print to console only -----
# # # # # # # #         title = fields.get(NAME_FIELD) or rec["id"]
# # # # # # # #         await Actor.log.info(f"\n=== {title} ({lat}, {lng}) ===")
# # # # # # # #         await Actor.log.info(f"Shopping malls nearby:\n{format_items_text(malls, origin)}")
# # # # # # # #         await Actor.log.info(f"\nMRT/Train stations nearby:\n{format_items_text(stations, origin)}")
# # # # # # # #         await Actor.log.info(f"\nSchools nearby:\n{format_items_text(schools, origin)}\n")

# # # # # # # #         processed += 1

# # # # # # # #     await Actor.log.info(f"Processed {processed} record(s).")
# # # # # # # #     await Actor.exit()

# # # # # # # # if __name__ == "__main__":
# # # # # # # #     import asyncio; asyncio.run(main())

# # # # # # # # # import os, math, googlemaps
# # # # # # # # # from pathlib import Path

# # # # # # # # # # ---------- config ----------
# # # # # # # # # GOOGLE_API_KEY = 'AIzaSyAmHIhFcHWiB-uSnY7G-uqtLi2AjqONyyM'
# # # # # # # # # RADIUS_METERS = 5000
# # # # # # # # # LIMIT_EACH = 3
# # # # # # # # # OUT_DIR = Path("amenities_output")
# # # # # # # # # OUT_DIR.mkdir(exist_ok=True)

# # # # # # # # # # Hardcoded test rows
# # # # # # # # # RECORDS = [
# # # # # # # # #     {
# # # # # # # # #         "id": "rec-1",
# # # # # # # # #         "name": "UPPERHOUSE at Orchard Boulevard",
# # # # # # # # #         "lat": 1.3026724337887847,
# # # # # # # # #         "lng": 103.82373551395058,
# # # # # # # # #         "flag": "Updated",
# # # # # # # # #     },
# # # # # # # # #     {"id": "rec-2", "name": "Skip example", "lat": 1.30, "lng": 103.82, "flag": "Processed"},
# # # # # # # # # ]

# # # # # # # # # # ---------- helpers ----------
# # # # # # # # # def haversine_km(lat1, lon1, lat2, lon2) -> float:
# # # # # # # # #     R = 6371.0
# # # # # # # # #     phi1, phi2 = math.radians(lat1), math.radians(lat2)
# # # # # # # # #     dphi = math.radians(lat2 - lat1)
# # # # # # # # #     dlmb = math.radians(lon2 - lon1)
# # # # # # # # #     a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlmb/2)**2
# # # # # # # # #     return 2 * R * math.asin(math.sqrt(a))

# # # # # # # # # def places_nearby(client, origin, type_, radius, limit):
# # # # # # # # #     lat, lng = origin
# # # # # # # # #     results, token = [], None
# # # # # # # # #     while len(results) < limit:
# # # # # # # # #         resp = client.places_nearby(location=(lat, lng), radius=radius, type=type_, page_token=token)
# # # # # # # # #         results.extend(resp.get("results", []))
# # # # # # # # #         token = resp.get("next_page_token")
# # # # # # # # #         if not token:
# # # # # # # # #             break
# # # # # # # # #     return results[:limit]

# # # # # # # # # def format_section(title, items, origin):
# # # # # # # # #     lat0, lng0 = origin
# # # # # # # # #     lines = []
# # # # # # # # #     for r in items:
# # # # # # # # #         name = r.get("name", "Unknown")
# # # # # # # # #         vicinity = r.get("vicinity", "")
# # # # # # # # #         loc = r.get("geometry", {}).get("location", {})
# # # # # # # # #         dist = haversine_km(lat0, lng0, loc.get("lat", lat0), loc.get("lng", lng0))
# # # # # # # # #         lines.append(f'<li>{name} – {dist:.1f} km away{(" ("+vicinity+")") if vicinity else ""}</li>')
# # # # # # # # #     return f"<h3>{title} nearby:</h3>\n<ul>\n" + "\n".join(lines) + "\n</ul>"

# # # # # # # # # def build_html(client, lat, lng, radius=RADIUS_METERS, limit=LIMIT_EACH) -> str:
# # # # # # # # #     origin = (lat, lng)
# # # # # # # # #     schools = places_nearby(client, origin, "school", radius, limit)

# # # # # # # # #     # Merge a few station types, then dedupe by place_id
# # # # # # # # #     stations_raw = []
# # # # # # # # #     for t in ["subway_station", "train_station", "transit_station"]:
# # # # # # # # #         stations_raw += places_nearby(client, origin, t, radius, limit)
# # # # # # # # #     seen, stations = set(), []
# # # # # # # # #     for s in stations_raw:
# # # # # # # # #         pid = s.get("place_id")
# # # # # # # # #         if pid and pid not in seen:
# # # # # # # # #             stations.append(s); seen.add(pid)
# # # # # # # # #         if len(stations) >= limit:
# # # # # # # # #             break

# # # # # # # # #     malls = places_nearby(client, origin, "shopping_mall", radius, limit)

# # # # # # # # #     return "\n".join([
# # # # # # # # #         format_section("Shopping malls", malls, origin),
# # # # # # # # #         format_section("MRT/Train stations", stations, origin),
# # # # # # # # #         format_section("Schools", schools, origin),
# # # # # # # # #     ])

# # # # # # # # # # ---------- main ----------
# # # # # # # # # def main():
# # # # # # # # #     if not GOOGLE_API_KEY or GOOGLE_API_KEY == "PASTE_KEY_HERE":
# # # # # # # # #         raise SystemExit("Set GOOGLE_API_KEY env var or edit the script with your key.")

# # # # # # # # #     client = googlemaps.Client(key=GOOGLE_API_KEY)
# # # # # # # # #     processed = 0

# # # # # # # # #     for r in RECORDS:
# # # # # # # # #         if r.get("flag") != "Updated":
# # # # # # # # #             continue

# # # # # # # # #         html = build_html(client, r["lat"], r["lng"])
# # # # # # # # #         # Save per record
# # # # # # # # #         out_path = OUT_DIR / f"{r['id']}.html"
# # # # # # # # #         out_path.write_text(html, encoding="utf-8")
# # # # # # # # #         print(f"[OK] {r['name']} -> {out_path} ({len(html)} chars)")
# # # # # # # # #         processed += 1

# # # # # # # # #     print(f"Processed {processed} record(s). Output folder: {OUT_DIR.resolve()}")

# # # # # # # # # if __name__ == "__main__":
# # # # # # # # #     main()

