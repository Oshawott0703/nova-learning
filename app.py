import streamlit as st
from supabase import create_client
from streamlit_cookies_controller import CookieController
from cryptography.fernet import Fernet, InvalidToken
import json
from curriculum_loader import load_curriculum
import random
import time
from datetime import date, timedelta

st.set_page_config(page_title="NOVA | Learn without limits", page_icon="nova-icon.svg", layout="wide")

cookie_controller = CookieController(key="nova_cookie_controller")
COOKIE_ENCRYPTION_KEY = st.secrets.get("COOKIE_ENCRYPTION_KEY", "")
COOKIE_SECURE = str(st.context.url).startswith("https://")
try:
    browser_profile_name = cookie_controller.get("nova_profile_name")
except Exception:
    browser_profile_name = None

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
:root{
  --nova-bg:#0b0d12;--nova-surface:#11151c;--nova-raised:#171c25;
  --nova-line:#262d39;--nova-text:#f2f4f8;--nova-muted:#9aa4b2;
  --nova-violet:#9a86ff;--nova-cyan:#75dce5;
}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif;color:var(--nova-text)}
.stApp{background:var(--nova-bg)}
[data-testid="stHeader"]{background:rgba(11,13,18,.92)}
[data-testid="stSidebar"]{background:#0e1117;border-right:1px solid var(--nova-line)}
[data-testid="stSidebar"]>div:first-child{padding-top:1.35rem}
h1,h2,h3,h4,.brand{font-family:'Manrope',sans-serif;letter-spacing:-.035em}
h1{font-size:2.45rem;font-weight:700;line-height:1.12;margin:.25rem 0 .65rem}
h2{font-size:1.55rem;font-weight:700}
h3{font-size:1.12rem;font-weight:700}
p{line-height:1.65}
.muted,.small-note{color:var(--nova-muted)}
.small-note{font-size:.8rem}
.eyebrow{color:var(--nova-cyan);font-size:.68rem;font-weight:700;letter-spacing:.16em;text-transform:uppercase}
.brand{font-size:1.35rem;font-weight:800;letter-spacing:.12em;color:#fff}
.brand span{color:var(--nova-violet)}
.hero{padding:2.1rem 2.25rem;border:1px solid #303746;border-radius:14px;background:linear-gradient(110deg,#171b29 0%,#11151c 72%);margin:.4rem 0 2rem}
.panel{background:var(--nova-surface);border:1px solid var(--nova-line);border-radius:12px;padding:1.35rem;height:100%}
.metric{font-family:'Manrope',sans-serif;font-size:1.85rem;font-weight:800;letter-spacing:-.04em}
div.stButton>button{border-radius:8px;border:1px solid #7565c9;background:#7565c9;color:#fff;font-weight:600;min-height:2.7rem;transition:background .15s ease,border-color .15s ease}
div.stButton>button:hover{border-color:var(--nova-violet);background:#8876e8;color:#fff}
div.stButton>button:focus{box-shadow:0 0 0 2px rgba(154,134,255,.25)}
.stSelectbox>div>div,.stTextInput>div>div,.stTextArea textarea{background:var(--nova-surface)!important;border-color:var(--nova-line)!important;color:var(--nova-text)!important;border-radius:8px!important}
[data-testid="stMetric"]{background:transparent;border:0;padding:.4rem 0}
[data-testid="stMetricValue"]{font-family:'Manrope',sans-serif;font-weight:800;letter-spacing:-.04em}
[data-testid="stMetricLabel"]{color:var(--nova-muted)}
[data-testid="stExpander"]{border:1px solid var(--nova-line);border-radius:10px;background:var(--nova-surface)}
[data-testid="stChatMessage"]{background:var(--nova-surface);border:1px solid var(--nova-line);border-radius:12px}
hr{border-color:var(--nova-line);margin:1.6rem 0}
section[data-testid="stSidebar"] .stRadio label{padding:.42rem .55rem;border-radius:7px;font-size:.91rem}
section[data-testid="stSidebar"] .stRadio label:hover{background:#1a202b}
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p{line-height:1.45}
.stProgress>div>div>div>div{background:var(--nova-violet)}
</style>
""", unsafe_allow_html=True)

ASSESSMENTS = ["JMSS", "NAPLAN", "Selective school exams", "Academic scholarships", "ICAS", "VHAP", "University entrance preparation", "Other school entrance examinations"]
QUESTIONS = {
    "JMSS": [
        {"topic":"Mathematical reasoning","q":"A bacteria culture contains 1,000 bacteria and doubles every hour. How many bacteria will there be after 3 hours?","choices":["3,000","4,000","8,000","9,000"],"answer":"8,000","why":"The amount doubles three times: 1,000 → 2,000 → 4,000 → 8,000."},
        {"topic":"Scientific reasoning","q":"A student changes the amount of light reaching a plant and measures its growth. What is the independent variable?","choices":["Plant growth","Amount of light","Type of ruler","Number of leaves"],"answer":"Amount of light","why":"The independent variable is the factor deliberately changed: the amount of light."},
        {"topic":"Logical reasoning","q":"All glips are round. Some round objects are blue. Which statement must be true?","choices":["All glips are blue","Some glips are blue","All glips are round","No glips are blue"],"answer":"All glips are round","why":"This is directly stated in the first premise. The information does not tell us whether any glips are blue."}
    ],
    "NAPLAN": [
        {"topic":"Numeracy","q":"A book costs $12. A student buys 3 books. What is the total cost?","choices":["$24","$30","$36","$42"],"answer":"$36","why":"12 × 3 = 36, so the total is $36."},
        {"topic":"Numeracy","q":"Which fraction is equivalent to 0.5?","choices":["1/4","1/2","1/3","3/4"],"answer":"1/2","why":"One half is equal to 0.5 or 50%."}
    ],
    "Selective school exams": [
        {"topic":"Numerical reasoning","q":"A sequence is 4, 7, 10, 13, __. What is the next number?","choices":["14","15","16","17"],"answer":"16","why":"Each term increases by 3, so 13 + 3 = 16."}
    ],
    "Academic scholarships": [
        {"topic":"Problem solving","q":"A club has 24 members. One quarter are absent. How many attend?","choices":["6","12","18","20"],"answer":"18","why":"One quarter of 24 is 6 absent, leaving 24 − 6 = 18."}
    ],
    "ICAS": [
        {"topic":"Mathematics","q":"What is 15% of 200?","choices":["15","20","30","45"],"answer":"30","why":"10% of 200 is 20 and 5% is 10; together they make 30."}
    ],
    "VHAP": [
        {"topic":"Critical thinking","q":"A claim is supported by several carefully collected observations. What is the strongest next step?","choices":["Ignore conflicting evidence","Check whether the method was reliable","Assume the claim is always true","Stop collecting information"],"answer":"Check whether the method was reliable","why":"Reliable methods and evidence quality help determine how strongly observations support a claim."}
    ],
    "University entrance preparation": [
        {"topic":"Quantitative reasoning","q":"If 5x = 35, what is x?","choices":["5","6","7","8"],"answer":"7","why":"Divide both sides by 5: x = 35 ÷ 5 = 7."}
    ],
    "Other school entrance examinations": [
        {"topic":"Reasoning","q":"Which word does not belong: triangle, square, circle, cube?","choices":["Triangle","Square","Circle","Cube"],"answer":"Cube","why":"A cube is a three-dimensional solid; the others are two-dimensional shapes."}
    ]
}


DIAGNOSTIC_SUBJECTS = ["Mathematics", "Science", "English", "Reasoning", "Digital Technology"]
YEAR_LEVELS = ["Prep"] + [f"Year {year}" for year in range(1, 13)]
AGE_RANGES = ["Under 6", "6–7", "8–9", "10–11", "12–13", "14–15", "16–17", "18 or older", "Prefer not to say"]

# Year-banded diagnostic bank. Each learner receives questions matched to their
# selected school stage rather than the same foundation questions.
DIAGNOSTIC_LEVEL_BANDS = {
    "Prep–Year 2": ["Prep", "Year 1", "Year 2"],
    "Years 3–5": ["Year 3", "Year 4", "Year 5"],
    "Years 6–8": ["Year 6", "Year 7", "Year 8"],
    "Years 9–10": ["Year 9", "Year 10"],
    "Years 11–12": ["Year 11", "Year 12"]
}

def diagnostic_band_for_year(year):
    for band, levels in DIAGNOSTIC_LEVEL_BANDS.items():
        if year in levels:
            return band
    return "Years 3–5"


def diagnostic_explanation(subject, question):
    topic = question.get("topic", "this topic").lower()
    answer = question.get("answer", "the correct option")
    concept_notes = {
        "Mathematics": [
            (("fraction",), "Fractions describe equal parts of a whole. Check what the numerator and denominator represent, then apply the operation to those parts."),
            (("percentage",), "A percentage is a quantity out of 100. Work out the percentage amount first, then use it in the context of the question."),
            (("ratio",), "A ratio compares quantities in a fixed relationship. Scale every part by the same factor to keep the relationship equivalent."),
            (("statistics", "data interpretation"), "Read the data carefully and apply the correct statistical measure. For a median, order the values and identify the middle one."),
            (("algebra", "linear function", "quadratic", "function"), "Use the structure of the expression and apply inverse operations while keeping both sides of an equation balanced."),
            (("trigonometry",), "Trigonometric ratios connect angles and side lengths. Identify the known sides and angle before choosing sine, cosine or tangent."),
            (("probability",), "For equally likely outcomes, probability is the number of favourable outcomes divided by the total number of possible outcomes."),
            (("differentiation",), "Differentiation finds a function's rate of change. For a power of x, multiply by the exponent and reduce the exponent by one."),
            (("integration",), "Integration reverses differentiation. For a power of x, increase the exponent by one and divide by the new exponent; include a constant of integration."),
            (("bayesian",), "Bayesian reasoning updates an initial belief using how strongly the observed evidence supports each possible explanation."),
            (("statistical inference",), "Statistical inference uses sample evidence to estimate or test something about a wider population."),
            (("algorithm analysis",), "Algorithm analysis considers how the time or memory required changes as the input becomes larger.")
        ],
        "Science": [
            (("cell",), "Cell structures have specialised roles. Match the structure to the job described, such as controlling what enters and leaves the cell."),
            (("chemical", "equilibrium"), "Chemical changes involve particles rearranging to form different substances. Use the evidence in the question to distinguish a chemical change from a physical one."),
            (("physics", "motion", "mechanics", "force"), "Use the relevant physical relationship and keep units consistent. For force, Newton's second law is F = m × a."),
            (("genetics", "biology"), "Genetics explains how characteristics are inherited and how variation can occur within populations."),
            (("ecosystem", "ecology"), "An ecosystem contains interacting organisms and their environment. A change in one population can affect other populations in the food web."),
            (("earth", "space"), "Earth and space questions rely on explaining observable patterns using the motion and properties of Earth and other objects."),
            (("scientific",), "A sound investigation changes the independent variable, measures the dependent variable and controls other relevant variables.")
        ],
        "English": [
            (("inference", "critical interpretation", "comparative analysis"), "An inference must be supported by clues in the text. Combine what the author states with what those details reasonably suggest."),
            (("grammar", "language",), "Grammar and language choices affect meaning and clarity. Check how the words and punctuation function in the sentence."),
            (("rhetoric", "argument", "evidence"), "Evaluate the claim, the evidence supporting it and the techniques used to influence the reader."),
            (("writing", "style", "text structure"), "Effective writing is shaped for its purpose and audience. Organisation, precise vocabulary and relevant evidence help communicate ideas clearly."),
            (("reading", "context",), "Use details from the passage and its context. Avoid choosing an interpretation that goes beyond the available evidence.")
        ],
        "Reasoning": [
            (("pattern", "sequence"), "Look for a consistent rule connecting each term or item. Test the rule against more than one step before choosing an answer."),
            (("deductive", "formal logic", "logical"), "Deductive reasoning uses the stated premises. A conclusion must follow from those premises; it cannot rely on extra assumptions."),
            (("numerical", "quantitative"), "Translate the information into a clear calculation, keep track of units and check whether the result fits the question."),
            (("bayesian", "probability"), "Reason about how likely each outcome is, and distinguish what is possible from what the evidence actually supports."),
            (("decision", "critical thinking"), "Compare the available evidence and options against the stated goal. Avoid conclusions that depend on unsupported assumptions."),
            (("systems",), "Systems thinking considers how parts interact and how a change in one part can affect the whole system.")
        ],
        "Digital Technology": [
            (("programming", "algorithm", "computational"), "An algorithm is a precise sequence of steps. Trace the instructions in order and check how repetition, conditions and stored values affect the result."),
            (("data",), "Data needs to be represented and interpreted carefully. Choose a structure or visualisation that fits the type of information and the question being asked."),
            (("cyber", "digital safety", "privacy"), "Digital safety involves protecting personal information, accounts and devices. Use privacy-aware choices and verify requests before sharing information."),
            (("network",), "Networks allow devices to communicate using agreed rules and addressing systems. Identify what each part of the network is responsible for."),
            (("system",), "A digital system combines hardware, software, data and processes to achieve a purpose."),
            (("logic",), "Boolean logic uses true/false values and logical operations. Evaluate each condition carefully before deciding the final result.")
        ]
    }
    explanation = "Use the wording and evidence in the question to identify the concept being tested, then check how the correct option fits it."
    for keywords, note in concept_notes.get(subject, []):
        if any(keyword in topic for keyword in keywords):
            explanation = note
            break
    return f"The correct answer is **{answer}**. {explanation}"


def diagnostic_placement_note(accuracy):
    if accuracy >= 85:
        return "Strong result · ready to explore more challenging work in this subject."
    if accuracy >= 65:
        return "Developing securely · continue with this level and extend your skills."
    if accuracy >= 40:
        return "Building understanding · practise the focus topics before moving ahead."
    return "Foundation focus · revisit key concepts and build confidence step by step."

DIAGNOSTIC_QUESTIONS_BY_BAND = {
    "Prep–Year 2": {
        "Mathematics": [
            {"topic":"Number","q":"There are 14 birds. 6 fly away and 3 more arrive. How many birds are there now?","choices":["9","11","17","23"],"answer":"11"},
            {"topic":"Place value","q":"Which number has 4 tens and 7 ones?","choices":["407","74","47","4.7"],"answer":"47"},
            {"topic":"Addition and subtraction","q":"A box holds 20 pencils. 8 are taken out. How many remain?","choices":["10","12","18","28"],"answer":"12"},
            {"topic":"Measurement","q":"Which unit is most suitable for measuring the length of a classroom?","choices":["Centimetres","Metres","Litres","Kilograms"],"answer":"Metres"}
        ],
        "Science": [
            {"topic":"Living things","q":"Which feature do all living things need to do at some point in their life cycle?","choices":["Make their own light","Grow and change","Have leaves","Live on land"],"answer":"Grow and change"},
            {"topic":"Materials","q":"Which material is most suitable for a clear window?","choices":["Cardboard","Cotton","Glass","Wood"],"answer":"Glass"},
            {"topic":"Earth and space","q":"What causes day and night on Earth?","choices":["Earth spinning on its axis","The Moon changing shape","The Sun orbiting Earth each day","Clouds covering the sky"],"answer":"Earth spinning on its axis"},
            {"topic":"Scientific investigation","q":"A student tests which paper towel absorbs most water. What should stay the same for a fair comparison?","choices":["The brand being tested","The amount of water used","The result","The towel's absorbency"],"answer":"The amount of water used"}
        ],
        "English": [
            {"topic":"Reading","q":"A story says, 'Luca zipped his coat and watched the snow fall.' Which season is most likely?","choices":["Summer","Winter","Spring","Autumn"],"answer":"Winter"},
            {"topic":"Grammar","q":"Choose the sentence with correct punctuation.","choices":["Where are you going.","Where are you going?","Where are you going!","Where are you going,"],"answer":"Where are you going?"},
            {"topic":"Vocabulary","q":"Which word is closest in meaning to 'enormous'?","choices":["Tiny","Huge","Quiet","Careful"],"answer":"Huge"},
            {"topic":"Writing","q":"Which detail would best support the sentence 'The garden was full of life'?","choices":["A bird nested in the tree and bees visited the flowers","The gate was painted blue","The path was made of stone","The fence was built last year"],"answer":"A bird nested in the tree and bees visited the flowers"}
        ],
        "Reasoning": [
            {"topic":"Patterns","q":"What comes next: 2, 4, 6, 8, ...?","choices":["9","10","11","12"],"answer":"10"},
            {"topic":"Classification","q":"Which item does not belong with the others?","choices":["Apple","Pear","Carrot","Peach"],"answer":"Carrot"},
            {"topic":"Spatial reasoning","q":"A shape has 3 straight sides and 3 corners. What is it?","choices":["Circle","Square","Triangle","Rectangle"],"answer":"Triangle"},
            {"topic":"Logical thinking","q":"All the red blocks are in a bag. This block is red. What must be true?","choices":["It is in the bag","It is blue","It is bigger than the bag","It is made of metal"],"answer":"It is in the bag"}
        ],
        "Digital Technology": [
            {"topic":"Digital systems","q":"Which device is mainly used to move a pointer and select items on a computer?","choices":["Mouse","Speaker","Printer","Microphone"],"answer":"Mouse"},
            {"topic":"Algorithms","q":"A robot must move forward three spaces. What makes the clearest instruction?","choices":["Move a bit","Move forward 3 spaces","Go somewhere","Finish now"],"answer":"Move forward 3 spaces"},
            {"topic":"Data","q":"Which is the best way to show how many students chose each favourite fruit?","choices":["A picture or bar graph","A random story","A password list","A blank page"],"answer":"A picture or bar graph"},
            {"topic":"Digital safety","q":"A stranger online asks for your home address. What should you do?","choices":["Send it","Post it publicly","Do not share it and tell a trusted adult","Guess an address"],"answer":"Do not share it and tell a trusted adult"}
        ]
    },
    "Years 3–5": {
        "Mathematics": [
            {"topic":"Fractions","q":"A ribbon is 3/4 m long. Mia uses 1/3 of the ribbon. How much does she use?","choices":["1/4 m","2/4 m","1/3 m","3/7 m"],"answer":"1/4 m"},
            {"topic":"Multiplication and division","q":"A school orders 18 boxes with 24 pencils in each. How many pencils arrive?","choices":["342","412","432","442"],"answer":"432"},
            {"topic":"Decimals","q":"Which decimal is greatest?","choices":["0.608","0.68","0.618","0.6081"],"answer":"0.68"},
            {"topic":"Measurement","q":"A rectangle is 9 cm long and 4 cm wide. What is its perimeter?","choices":["13 cm","26 cm","36 cm","72 cm"],"answer":"26 cm"}
        ],
        "Science": [
            {"topic":"Ecosystems","q":"In a food chain, grass → rabbit → fox, what role does the rabbit have?","choices":["Producer","Primary consumer","Decomposer","Non-living factor"],"answer":"Primary consumer"},
            {"topic":"States of matter","q":"A puddle disappears on a warm day. Which process has occurred?","choices":["Freezing","Condensation","Evaporation","Melting"],"answer":"Evaporation"},
            {"topic":"Forces","q":"A moving toy car slows down on carpet. Which force is mainly responsible?","choices":["Friction","Magnetism","Gravity disappearing","Light"],"answer":"Friction"},
            {"topic":"Scientific investigation","q":"A student changes the amount of sunlight given to plants and measures growth. What is the dependent variable?","choices":["Amount of sunlight","Plant growth","Type of ruler","Length of the experiment only"],"answer":"Plant growth"}
        ],
        "English": [
            {"topic":"Inference","q":"'Amir glanced at the dark clouds and hurried to bring the washing inside.' What can you infer?","choices":["He expects rain","He is going swimming","It is midnight","The washing is already dry"],"answer":"He expects rain"},
            {"topic":"Grammar","q":"Which sentence uses an apostrophe correctly to show that the bag belongs to one girl?","choices":["The girls bag is red.","The girl's bag is red.","The girls' bag is red.","The girl,s bag is red."],"answer":"The girl's bag is red."},
            {"topic":"Text structure","q":"Which feature is most likely to help a reader find information quickly in a non-fiction book?","choices":["A contents page","A surprise ending","Dialogue only","A character's diary"],"answer":"A contents page"},
            {"topic":"Writing","q":"Which sentence best combines the ideas without repeating information?","choices":["The storm was loud. The storm was strong.","The powerful storm rattled the windows.","There was a storm and it stormed.","The storm was a storm outside."],"answer":"The powerful storm rattled the windows."}
        ],
        "Reasoning": [
            {"topic":"Number patterns","q":"Find the next number: 5, 11, 17, 23, ...","choices":["27","28","29","30"],"answer":"29"},
            {"topic":"Logical deduction","q":"Every member of the chess club practises weekly. Priya is a member. What follows?","choices":["Priya practises weekly","Everyone practises chess","Priya wins every game","Only Priya practises"],"answer":"Priya practises weekly"},
            {"topic":"Problem solving","q":"A bus has 48 seats. Three quarters are occupied. How many seats are occupied?","choices":["12","24","36","40"],"answer":"36"},
            {"topic":"Spatial reasoning","q":"A cube has how many faces?","choices":["4","6","8","12"],"answer":"6"}
        ],
        "Digital Technology": [
            {"topic":"Algorithms","q":"A sequence repeats the same four instructions five times. Which programming structure is most suitable?","choices":["A loop","A comment","A variable name only","A file extension"],"answer":"A loop"},
            {"topic":"Data","q":"A class records daily temperatures for a month. Which graph best shows change over time?","choices":["Line graph","Pie chart of names","Map key","Venn diagram"],"answer":"Line graph"},
            {"topic":"Digital systems","q":"Which statement best describes the relationship between hardware and software?","choices":["Hardware is physical; software is instructions and programs","They are exactly the same","Software is always a cable","Hardware only means websites"],"answer":"Hardware is physical; software is instructions and programs"},
            {"topic":"Digital citizenship","q":"You want to use an image you found online in a school project. What is the best first step?","choices":["Assume every image is free to use","Check its licence and attribution requirements","Remove the creator's name","Claim you made it"],"answer":"Check its licence and attribution requirements"}
        ]
    },
    "Years 6–8": {
        "Mathematics": [
            {"topic":"Algebra","q":"Solve 3(2x - 5) = 21.","choices":["x = 4","x = 6","x = 8","x = 9"],"answer":"x = 6"},
            {"topic":"Percentages","q":"A jacket costs $80 and is discounted by 15%. What is the sale price?","choices":["$12","$65","$68","$72"],"answer":"$68"},
            {"topic":"Ratio","q":"A drink uses concentrate and water in the ratio 2:7. How much water is needed for 6 cups of concentrate?","choices":["9 cups","14 cups","18 cups","21 cups"],"answer":"21 cups"},
            {"topic":"Statistics","q":"The scores are 4, 7, 7, 9, 13. What is the median?","choices":["7","8","9","13"],"answer":"7"}
        ],
        "Science": [
            {"topic":"Cells","q":"Which cell structure controls movement of substances into and out of the cell?","choices":["Cell membrane","Nucleus","Chloroplast","Cell wall only"],"answer":"Cell membrane"},
            {"topic":"Chemical science","q":"Which observation is strongest evidence that a new substance may have formed in a reaction?","choices":["A gas forms and a new solid appears","A solid is cut in half","Water is poured into a cup","A material changes shape only"],"answer":"A gas forms and a new solid appears"},
            {"topic":"Physics","q":"A 3 kg object accelerates at 4 m/s². What resultant force acts on it?","choices":["0.75 N","7 N","12 N","24 N"],"answer":"12 N"},
            {"topic":"Ecology","q":"If a predator population falls sharply, what may happen to its prey population initially?","choices":["It may increase","It must become extinct","It stops reproducing","It becomes a producer"],"answer":"It may increase"}
        ],
        "English": [
            {"topic":"Inference and evidence","q":"A narrator describes a character avoiding eye contact, speaking briefly and repeatedly checking the exit. Which inference is best supported?","choices":["The character may feel uncomfortable or eager to leave","The character is certainly dishonest","The character cannot understand language","The character is enjoying a celebration"],"answer":"The character may feel uncomfortable or eager to leave"},
            {"topic":"Language analysis","q":"In 'the wind clawed at the shutters', which technique is used?","choices":["Personification","Alliteration only","Hyperbole only","Onomatopoeia"],"answer":"Personification"},
            {"topic":"Argument","q":"Which evidence would best support a claim that a school recycling program reduces waste?","choices":["Measured waste amounts before and after the program","A student's favourite colour","A slogan without data","An unrelated news headline"],"answer":"Measured waste amounts before and after the program"},
            {"topic":"Grammar","q":"Which sentence has a correctly punctuated introductory clause?","choices":["After the match, the team reviewed its performance.","After the match the, team reviewed its performance.","After, the match the team reviewed its performance.","After the match the team, reviewed its performance."],"answer":"After the match, the team reviewed its performance."}
        ],
        "Reasoning": [
            {"topic":"Numerical reasoning","q":"A value increases from 80 to 100. What is the percentage increase?","choices":["20%","25%","30%","40%"],"answer":"25%"},
            {"topic":"Deductive logic","q":"No reptiles are warm-blooded. All snakes are reptiles. Which conclusion follows?","choices":["No snakes are warm-blooded","All warm-blooded animals are snakes","Some snakes are mammals","No reptiles are animals"],"answer":"No snakes are warm-blooded"},
            {"topic":"Sequences","q":"What comes next: 2, 6, 12, 20, 30, ...?","choices":["36","40","42","44"],"answer":"42"},
            {"topic":"Critical thinking","q":"A survey about school lunches is answered only by students who use the canteen. What is the main limitation?","choices":["The sample may exclude students with different views","The sample is automatically random","The results prove every student agrees","The questions must be mathematical"],"answer":"The sample may exclude students with different views"}
        ],
        "Digital Technology": [
            {"topic":"Programming","q":"What is the value of total after this pseudocode? total = 0; repeat 4 times: total = total + 3","choices":["3","7","12","16"],"answer":"12"},
            {"topic":"Data representation","q":"Why might a computer use binary to represent data?","choices":["Digital circuits can reliably represent two states","It makes every file smaller","It removes the need for memory","It is the only way humans count"],"answer":"Digital circuits can reliably represent two states"},
            {"topic":"Cybersecurity","q":"Which practice best reduces the risk of account compromise?","choices":["Use unique passwords and multi-factor authentication","Reuse one password everywhere","Share passwords with classmates","Disable security updates"],"answer":"Use unique passwords and multi-factor authentication"},
            {"topic":"Systems thinking","q":"A website becomes slow when many users access it simultaneously. Which factor is most directly under pressure?","choices":["Server capacity and available resources","The colour of the logo","The users' keyboard layout","The file names on one device"],"answer":"Server capacity and available resources"}
        ]
    },
    "Years 9–10": {
        "Mathematics": [
            {"topic":"Quadratics","q":"Solve x² - 5x + 6 = 0.","choices":["x = 2 or x = 3","x = -2 or x = -3","x = 1 or x = 6","x = -1 or x = -6"],"answer":"x = 2 or x = 3"},
            {"topic":"Trigonometry","q":"In a right triangle, the opposite side is 6 and the hypotenuse is 10. What is sin θ?","choices":["0.4","0.6","0.8","1.6"],"answer":"0.6"},
            {"topic":"Probability","q":"A fair six-sided die is rolled twice. What is the probability of getting two sixes?","choices":["1/6","1/12","1/18","1/36"],"answer":"1/36"},
            {"topic":"Linear functions","q":"A line has gradient 3 and y-intercept -2. Which equation represents it?","choices":["y = 3x - 2","y = -2x + 3","y = 3x + 2","y = x - 6"],"answer":"y = 3x - 2"}
        ],
        "Science": [
            {"topic":"Genetics","q":"In a simple dominant-recessive model, two heterozygous parents (Aa × Aa) have what probability of an aa offspring?","choices":["0%","25%","50%","75%"],"answer":"25%"},
            {"topic":"Chemical reactions","q":"In a closed system, 12 g of reactants form products. What is the total mass of products?","choices":["Less than 12 g","12 g","More than 12 g","It cannot be predicted from conservation of mass"],"answer":"12 g"},
            {"topic":"Motion","q":"A car's velocity changes from 5 m/s to 25 m/s in 4 s. What is its average acceleration?","choices":["4 m/s²","5 m/s²","6.25 m/s²","20 m/s²"],"answer":"5 m/s²"},
            {"topic":"Earth science","q":"Which process is primarily responsible for tectonic plates moving?","choices":["Heat-driven mantle convection and related forces","Daily changes in air pressure","Ocean tides alone","The phases of the Moon"],"answer":"Heat-driven mantle convection and related forces"}
        ],
        "English": [
            {"topic":"Comparative analysis","q":"Two texts describe the same event: one uses statistics and formal language; the other uses personal anecdotes and emotive language. What is the strongest comparison focus?","choices":["How each text's choices shape its audience's response","Which text has more paragraphs","Which author uses longer words only","Whether both texts have titles"],"answer":"How each text's choices shape its audience's response"},
            {"topic":"Rhetoric","q":"A writer asks, 'How many more warnings must we ignore?' mainly to:","choices":["Prompt reflection and emphasise urgency","Request an exact numerical answer","Introduce a neutral definition","Show a character's physical movement"],"answer":"Prompt reflection and emphasise urgency"},
            {"topic":"Argument evaluation","q":"A claim is supported by one personal anecdote but no broader evidence. What is the fairest evaluation?","choices":["The anecdote may illustrate the claim but cannot establish how common it is","The claim is automatically false","The anecdote proves the claim universally","No evidence can ever be useful"],"answer":"The anecdote may illustrate the claim but cannot establish how common it is"},
            {"topic":"Writing craft","q":"Which revision most improves cohesion between paragraphs?","choices":["Use a linking sentence that develops the previous idea and introduces the next","Repeat the same opening sentence","Add unrelated facts","Remove all topic sentences"],"answer":"Use a linking sentence that develops the previous idea and introduces the next"}
        ],
        "Reasoning": [
            {"topic":"Quantitative reasoning","q":"A solution is diluted from 40% concentration to 10% with the final volume 800 mL. Assuming the solute amount stays constant, what was the original volume?","choices":["100 mL","200 mL","400 mL","800 mL"],"answer":"200 mL"},
            {"topic":"Conditional logic","q":"If P implies Q, and Q is false, what can be concluded about P?","choices":["P must be false","P must be true","Q must be true","No conclusion is possible"],"answer":"P must be false"},
            {"topic":"Data interpretation","q":"A study reports correlation between screen time and sleep duration. Which conclusion is justified by correlation alone?","choices":["The variables are associated, but causation is not established","Screen time definitely causes all sleep changes","Sleep has no effect on anything","The sample must be biased"],"answer":"The variables are associated, but causation is not established"},
            {"topic":"Problem solving","q":"A task can be completed by A in 6 hours and by B in 3 hours. Working at constant rates together, how long will they take?","choices":["1 hour","2 hours","3 hours","4.5 hours"],"answer":"2 hours"}
        ],
        "Digital Technology": [
            {"topic":"Algorithms","q":"A binary search is applied to a sorted list of 1,024 items. Approximately how many comparisons are needed in the worst case?","choices":["10","32","512","1,024"],"answer":"10"},
            {"topic":"Programming logic","q":"What does the Boolean expression (A AND B) OR NOT C return when A=True, B=False and C=False?","choices":["True","False","Undefined","An error in all languages"],"answer":"True"},
            {"topic":"Networks","q":"What is the main role of DNS on the internet?","choices":["Translate domain names into IP addresses","Encrypt every file automatically","Store a user's passwords","Increase monitor resolution"],"answer":"Translate domain names into IP addresses"},
            {"topic":"Data ethics","q":"An app collects location data that is not needed for its main function. Which principle is most relevant?","choices":["Data minimisation","Maximum collection","Public disclosure","Unlimited retention"],"answer":"Data minimisation"}
        ]
    },
    "Years 11–12": {
        "Mathematics": [
            {"topic":"Differentiation","q":"For f(x) = 3x² - 4x + 7, what is f'(x)?","choices":["6x - 4","3x - 4","6x + 7","x³ - 4"],"answer":"6x - 4"},
            {"topic":"Integration","q":"Evaluate the indefinite integral ∫(4x³ - 2x) dx.","choices":["x⁴ - x² + C","12x² - 2 + C","4x⁴ - 2x² + C","x⁴ - 2x + C"],"answer":"x⁴ - x² + C"},
            {"topic":"Statistics","q":"A normal distribution has mean 70 and standard deviation 5. Approximately what percentage of values lie between 60 and 80?","choices":["About 68%","About 95%","About 99.7%","About 50%"],"answer":"About 95%"},
            {"topic":"Functions","q":"If f(x) = 2x + 1 and g(x) = x², what is (g ∘ f)(x)?","choices":["(2x + 1)²","2x² + 1","2x + 1","x² + 2x + 1 only when x=0"],"answer":"(2x + 1)²"}
        ],
        "Science": [
            {"topic":"Genetics","q":"A population is in Hardy–Weinberg equilibrium with recessive phenotype frequency 0.09. What is the recessive allele frequency q?","choices":["0.03","0.09","0.30","0.91"],"answer":"0.30"},
            {"topic":"Equilibrium","q":"For an exothermic equilibrium reaction, what is the effect of increasing temperature?","choices":["The equilibrium shifts towards reactants","The equilibrium shifts towards products","The equilibrium constant always becomes zero","There is no possible effect"],"answer":"The equilibrium shifts towards reactants"},
            {"topic":"Mechanics","q":"A 2 kg object is raised vertically by 5 m. Using g = 9.8 m/s², how much gravitational potential energy does it gain?","choices":["19.6 J","49 J","98 J","196 J"],"answer":"98 J"},
            {"topic":"Scientific evaluation","q":"A result differs substantially from the predicted model. What is the strongest scientific response?","choices":["Check methods and uncertainty, repeat where appropriate, and revise the model if evidence persists","Discard the result automatically","Change the data to fit the prediction","Assume the model must be correct"],"answer":"Check methods and uncertainty, repeat where appropriate, and revise the model if evidence persists"}
        ],
        "English": [
            {"topic":"Critical interpretation","q":"A narrator repeatedly claims to be objective while contradicting their own account. What is the most productive interpretation to investigate?","choices":["Whether the narrator is unreliable and how contradictions shape meaning","Whether the text contains enough adjectives","Whether every statement is factual","Whether the narrator uses first-person pronouns only"],"answer":"Whether the narrator is unreliable and how contradictions shape meaning"},
            {"topic":"Context and perspective","q":"When comparing texts from different historical contexts, which approach is strongest?","choices":["Analyse how context shapes values, assumptions and representation in each text","Assume language has the same meaning in every era","Ignore the audience and purpose","Compare word counts only"],"answer":"Analyse how context shapes values, assumptions and representation in each text"},
            {"topic":"Argument and evidence","q":"An author cites a study but omits its sample size and limitations. What should a critical reader do?","choices":["Evaluate the study's methods and whether the evidence supports the claim","Accept the claim because a study is mentioned","Reject all research automatically","Focus only on the author's tone"],"answer":"Evaluate the study's methods and whether the evidence supports the claim"},
            {"topic":"Writing and style","q":"Which revision best strengthens an analytical paragraph?","choices":["Integrate precise textual evidence and explain how language choices construct meaning","Add more plot summary","Replace analysis with unsupported opinion","Repeat the contention without development"],"answer":"Integrate precise textual evidence and explain how language choices construct meaning"}
        ],
        "Reasoning": [
            {"topic":"Bayesian reasoning","q":"A test has 90% sensitivity and 95% specificity. A condition affects 1% of people. Why can a positive result still have a relatively low probability of being a true positive?","choices":["The condition is rare, so false positives from the much larger unaffected group can be numerous","Sensitivity means 100% certainty","Specificity is irrelevant","The prevalence must equal the sensitivity"],"answer":"The condition is rare, so false positives from the much larger unaffected group can be numerous"},
            {"topic":"Formal logic","q":"Which statement is logically equivalent to 'If P, then Q'?","choices":["If not Q, then not P","If Q, then P","If not P, then not Q","P and Q are both true"],"answer":"If not Q, then not P"},
            {"topic":"Statistical inference","q":"A 95% confidence interval for a population mean is reported as [12, 18]. Which interpretation is most accurate?","choices":["The method used would capture the true mean in about 95% of repeated samples","95% of individual observations lie between 12 and 18","There is a 95% probability the fixed mean changes","The sample mean must be 15"],"answer":"The method used would capture the true mean in about 95% of repeated samples"},
            {"topic":"Decision analysis","q":"A project has expected benefit of $12,000 and expected cost of $9,500. Ignoring other factors, what is its expected net value?","choices":["$2,500","$9,500","$12,000","$21,500"],"answer":"$2,500"}
        ],
        "Digital Technology": [
            {"topic":"Algorithm analysis","q":"An algorithm performs approximately n² operations. If input size doubles, how does the operation count change approximately?","choices":["It doubles","It triples","It quadruples","It increases by a constant"],"answer":"It quadruples"},
            {"topic":"Data structures","q":"Which data structure is most suitable for processing items in the order they arrive?","choices":["Queue","Stack","Tree only","Unordered set"],"answer":"Queue"},
            {"topic":"Cybersecurity","q":"Why is salting password hashes useful?","choices":["It makes identical passwords produce different hashes and helps resist precomputed attacks","It makes passwords visible to administrators","It removes the need for hashing","It guarantees accounts cannot be compromised"],"answer":"It makes identical passwords produce different hashes and helps resist precomputed attacks"},
            {"topic":"Systems design","q":"A service must remain available if one server fails. Which design approach most directly supports this?","choices":["Redundancy and failover","A single larger monitor","Removing all backups","Storing credentials in source code"],"answer":"Redundancy and failover"}
        ]
    }
}


CURRICULUM_TARGET_PER_SUBJECT = 200
YEAR_LESSON_TARGETS = {
    "Prep": 16, "Year 1": 16, "Year 2": 16, "Year 3": 16, "Year 4": 16,
    "Year 5": 15, "Year 6": 15, "Year 7": 15, "Year 8": 15,
    "Year 9": 15, "Year 10": 15, "Year 11": 15, "Year 12": 15
}
SUBJECT_STRANDS = {
    "Mathematics": ["Number and algebra", "Measurement and geometry", "Statistics and probability", "Mathematical reasoning"],
    "Science": ["Biological sciences", "Chemical sciences", "Physical sciences", "Earth and space sciences", "Science inquiry"],
    "English": ["Reading and viewing", "Writing and creating", "Speaking and listening", "Language and literacy"],
    "Reasoning": ["Verbal reasoning", "Numerical reasoning", "Abstract and spatial reasoning", "Critical thinking"],
    "Digital Technology": ["Digital systems", "Data and information", "Algorithms and programming", "Digital citizenship"]
}


def find_lessons_for_topic(subject, topic):
    """Return published lessons that directly match a diagnostic focus area."""
    topic_keywords = {
        "Fractions": ["fraction"],
        "Patterns and algebra": ["algebra"],
        "Biology": ["photosynthesis", "cells"],
        "Physical science": ["forces and motion"],
        "Reading comprehension": ["reading comprehension"],
        "Writing": ["strong paragraphs", "persuasive writing"],
    }
    keywords = topic_keywords.get(topic, [])
    matches = []
    for lesson_name, lesson in LESSONS.items():
        if lesson.get("subject") != subject:
            continue
        searchable = " ".join([
            lesson_name,
            " ".join(lesson.get("goals", [])),
            " ".join(text for _, text in lesson.get("sections", []))
        ]).lower()
        if any(keyword in searchable for keyword in keywords):
            matches.append(lesson_name)
    return matches[:2]


LESSONS = {
    "Fractions: the essentials": {
        "subject": "Mathematics",
        "level": "Foundations",
        "year_level": "Year 5",
        "goals": ["Understand numerator and denominator", "Recognise equivalent fractions", "Find a fraction of a quantity"],
        "sections": [
            ("1. What is a fraction?", "A fraction represents equal parts of a whole. The denominator (bottom number) tells you how many equal parts make the whole. The numerator (top number) tells you how many of those parts are being considered."),
            ("2. Equivalent fractions", "Fractions can look different but represent the same value. For example, 1/2 and 2/4 are equivalent because both represent half. Multiply or divide the numerator and denominator by the same non-zero number to create an equivalent fraction."),
            ("3. Finding a fraction of an amount", "To find 1/4 of 20, divide 20 by 4 to get 5. For 3/4 of 20, find one quarter (5) and multiply by 3: the answer is 15.")
        ],
        "example": "A pizza is cut into 8 equal slices. If you eat 3 slices, you have eaten 3/8 of the pizza.",
        "quiz": [
            {"q":"In the fraction 5/9, what does the 9 represent?","choices":["The number of parts selected","The total number of equal parts","The number of whole pizzas","The answer to a multiplication"],"answer":"The total number of equal parts","why":"The denominator is the bottom number. It tells you the total number of equal parts."},
            {"q":"Which fraction is equivalent to 1/2?","choices":["2/3","2/4","3/5","1/4"],"answer":"2/4","why":"Multiply the numerator and denominator of 1/2 by 2 to get 2/4."},
            {"q":"What is 1/5 of 30?","choices":["5","6","10","15"],"answer":"6","why":"Divide 30 by 5. The result is 6."}
        ]
    },
    "Photosynthesis: how plants make food": {
        "subject": "Science",
        "level": "Foundations",
        "year_level": "Year 6",
        "goals": ["Describe photosynthesis", "Identify the materials plants use", "Explain why light matters"],
        "sections": [
            ("1. What is photosynthesis?", "Photosynthesis is the process plants use to make glucose, a type of sugar that stores chemical energy. It mainly takes place in the leaves, inside structures called chloroplasts."),
            ("2. What do plants need?", "Plants use light energy, water and carbon dioxide. Water is absorbed by the roots and travels through the plant. Carbon dioxide enters the leaves from the air."),
            ("3. What is produced?", "Photosynthesis produces glucose and oxygen. Plants use glucose for energy and growth, while oxygen is released into the air.")
        ],
        "example": "A useful word equation is: carbon dioxide + water —(light energy)→ glucose + oxygen.",
        "quiz": [
            {"q":"Which gas do plants take in for photosynthesis?","choices":["Oxygen","Carbon dioxide","Nitrogen","Hydrogen"],"answer":"Carbon dioxide","why":"Plants take in carbon dioxide from the air and use it with water and light energy."},
            {"q":"Where does photosynthesis mainly take place?","choices":["Chloroplasts","Roots","Flowers only","Soil"],"answer":"Chloroplasts","why":"Chloroplasts contain chlorophyll and are the main structures where photosynthesis occurs."},
            {"q":"Which substance is released during photosynthesis?","choices":["Carbon dioxide","Oxygen","Salt","Nitrogen"],"answer":"Oxygen","why":"Oxygen is produced during photosynthesis and released by the plant."}
        ]
    },
    "English: building strong paragraphs": {
        "subject": "English",
        "level": "Foundations",
        "year_level": "Year 5",
        "goals": ["Write a clear topic sentence", "Support ideas with evidence", "Explain how evidence supports a point"],
        "sections": [
            ("1. Start with a clear point", "A strong paragraph usually begins with a topic sentence. This sentence tells the reader the main idea that the paragraph will develop."),
            ("2. Add supporting evidence", "Support your point with a relevant example, fact, quotation or detail. Choose evidence that directly relates to your topic sentence."),
            ("3. Explain the evidence", "Do not leave evidence unexplained. Add sentences showing what the evidence means and how it supports your main point. Finish with a linking sentence when it helps the flow.")
        ],
        "example": "Topic sentence: School gardens can support learning. Evidence: Students can observe how plants grow. Explanation: This gives students a practical way to connect science ideas with real examples.",
        "quiz": [
            {"q":"What is the main job of a topic sentence?","choices":["Introduce the paragraph's main idea","List every source","Finish the whole essay","Add an unrelated detail"],"answer":"Introduce the paragraph's main idea","why":"The topic sentence tells the reader what the paragraph will mainly discuss."},
            {"q":"After including evidence, what should a writer usually do?","choices":["Change the topic","Explain how it supports the point","Repeat it without comment","Remove the topic sentence"],"answer":"Explain how it supports the point","why":"Explanation connects the evidence to the paragraph's main idea."},
            {"q":"Which evidence is strongest for a paragraph about plant growth?","choices":["A fact about plant growth","A story about a football match","A random opinion about music","A description of a car"],"answer":"A fact about plant growth","why":"Relevant evidence directly supports the paragraph's topic."}
        ]
    },
    "Percentages: making sense of parts": {
        "subject": "Mathematics", "level": "Foundations",
        "year_level": "Year 6",
        "goals": ["Explain what a percentage means", "Convert between fractions and percentages", "Calculate a percentage of an amount"],
        "sections": [
            ("1. What does percent mean?", "Percent means per hundred. So 25% means 25 out of every 100, which is also the fraction 25/100. Percentages are useful for comparing parts of different-sized wholes."),
            ("2. Converting fractions", "To convert a fraction to a percentage, divide the numerator by the denominator and multiply by 100. For example, 3/4 = 0.75 = 75%. You can also make an equivalent fraction with a denominator of 100 when convenient."),
            ("3. Finding a percentage of an amount", "Convert the percentage to a decimal, then multiply. To find 20% of 60, calculate 0.20 × 60 = 12. A useful check is that 10% is one tenth, so 20% is twice that amount.")
        ],
        "example": "A class has 30 students and 40% are learning French. Calculate 0.40 × 30 = 12 students.",
        "quiz": [
            {"q":"What does 35% mean?","choices":["35 out of 10","35 out of 100","100 out of 35","35 whole numbers"],"answer":"35 out of 100","why":"The word percent means per hundred."},
            {"q":"What is 1/4 as a percentage?","choices":["4%","20%","25%","40%"],"answer":"25%","why":"1 ÷ 4 = 0.25, and 0.25 × 100 = 25%."},
            {"q":"What is 15% of 200?","choices":["15","20","30","45"],"answer":"30","why":"0.15 × 200 = 30."},
            {"q":"A $50 item is reduced by 10%. How much is the reduction?","choices":["$2","$5","$10","$15"],"answer":"$5","why":"10% of $50 is 0.10 × 50 = $5."}
        ]
    },
    "Ratios: comparing quantities": {
        "subject": "Mathematics", "level": "Intermediate",
        "year_level": "Year 7",
        "goals": ["Write and interpret ratios", "Simplify ratios", "Use ratios to share quantities"],
        "sections": [
            ("1. What is a ratio?", "A ratio compares quantities. If a bowl contains 2 red counters and 3 blue counters, the ratio of red to blue is 2:3. The order matters: blue to red would be 3:2."),
            ("2. Simplifying ratios", "A ratio can be simplified by dividing every part by the same common factor. For example, 8:12 becomes 2:3 when both numbers are divided by 4. The comparison stays equivalent."),
            ("3. Sharing in a ratio", "To share 25 items in the ratio 2:3, add the parts: 2 + 3 = 5. Each part is 25 ÷ 5 = 5 items. The shares are 2 × 5 = 10 and 3 × 5 = 15.")
        ],
        "example": "Paint is mixed in a blue-to-yellow ratio of 1:4. For 10 cups of mixture, there are 2 cups blue and 8 cups yellow.",
        "quiz": [
            {"q":"A group has 4 cats and 6 dogs. What is the ratio of cats to dogs?","choices":["2:3","3:2","4:10","6:4"],"answer":"2:3","why":"4:6 simplifies by dividing both parts by 2."},
            {"q":"Which ratio is equivalent to 3:5?","choices":["5:3","6:10","9:10","3:10"],"answer":"6:10","why":"Multiplying both parts by 2 gives 6:10."},
            {"q":"Share 30 in the ratio 1:2. What is the larger share?","choices":["10","15","20","25"],"answer":"20","why":"There are 3 parts, each worth 10. The larger share is 2 × 10 = 20."},
            {"q":"In the ratio 2:7, how many total parts are there?","choices":["5","7","9","14"],"answer":"9","why":"Add the ratio parts: 2 + 7 = 9."}
        ]
    },
    "Algebra: expressions and equations": {
        "subject": "Mathematics", "level": "Intermediate",
        "year_level": "Year 8",
        "goals": ["Recognise variables and coefficients", "Simplify like terms", "Solve one-step and two-step equations"],
        "sections": [
            ("1. Variables and expressions", "A variable is a letter representing a number. In 4x + 3, x is the variable, 4 is its coefficient and 3 is a constant. An expression describes a value but does not include an equals sign."),
            ("2. Collecting like terms", "Like terms have the same variable raised to the same power. For example, 3x + 2x = 5x. But 3x and 2y are unlike terms, so they cannot be combined."),
            ("3. Solving equations", "An equation says two expressions are equal. Keep it balanced by doing the same operation to both sides. For 2x + 3 = 11, subtract 3 to get 2x = 8, then divide by 2 to get x = 4.")
        ],
        "example": "Solve 5y − 4 = 16. Add 4 to both sides: 5y = 20. Divide both sides by 5: y = 4.",
        "quiz": [
            {"q":"In 7a + 2, what is the coefficient of a?","choices":["2","7","a","9"],"answer":"7","why":"The coefficient is the number multiplying the variable."},
            {"q":"Simplify 4x + 3x.","choices":["7","7x","12x","x"],"answer":"7x","why":"Add the coefficients of like terms: 4 + 3 = 7."},
            {"q":"Solve x + 6 = 14.","choices":["6","8","14","20"],"answer":"8","why":"Subtract 6 from both sides to get x = 8."},
            {"q":"Solve 3m = 21.","choices":["6","7","18","24"],"answer":"7","why":"Divide both sides by 3 to get m = 7."}
        ]
    },
    "Cells: the building blocks of life": {
        "subject": "Science", "level": "Foundations",
        "year_level": "Year 7",
        "goals": ["Identify key cell structures", "Compare plant and animal cells", "Explain how cell structures support life"],
        "sections": [
            ("1. What is a cell?", "A cell is the basic structural and functional unit of living organisms. Some organisms consist of one cell, while plants and animals are made of many specialised cells working together."),
            ("2. Important cell structures", "The cell membrane controls what enters and leaves the cell. Cytoplasm is where many chemical reactions happen. The nucleus contains genetic material and helps control cell activities. Mitochondria release usable energy through cellular respiration."),
            ("3. Plant and animal cells", "Plant cells usually have a cellulose cell wall, chloroplasts for photosynthesis and a large permanent vacuole. Animal cells do not have a cell wall or chloroplasts. Both types have a cell membrane, cytoplasm, a nucleus and mitochondria.")
        ],
        "example": "A leaf cell often contains chloroplasts because it is exposed to light and can carry out photosynthesis.",
        "quiz": [
            {"q":"Which structure controls what enters and leaves a cell?","choices":["Nucleus","Cell membrane","Cell wall","Vacuole"],"answer":"Cell membrane","why":"The cell membrane acts as a selective boundary around the cell."},
            {"q":"Which structure contains most of a cell's genetic material?","choices":["Nucleus","Cytoplasm","Cell wall","Chloroplast"],"answer":"Nucleus","why":"The nucleus contains DNA and helps direct cell activities."},
            {"q":"Which structure is found in plant cells and is used for photosynthesis?","choices":["Mitochondrion","Chloroplast","Animal cell wall","Rib cage"],"answer":"Chloroplast","why":"Chloroplasts contain chlorophyll, which absorbs light energy."},
            {"q":"What is the basic unit of life?","choices":["Organ","Cell","Tissue","System"],"answer":"Cell","why":"Cells are the smallest units that carry out the processes of life."}
        ]
    },
    "Forces and motion": {
        "subject": "Science", "level": "Intermediate",
        "year_level": "Year 8",
        "goals": ["Identify common forces", "Distinguish balanced and unbalanced forces", "Describe how forces affect motion"],
        "sections": [
            ("1. What is a force?", "A force is a push or pull measured in newtons (N). Forces can act through contact, such as friction, or at a distance, such as gravity and magnetic forces."),
            ("2. Balanced and unbalanced forces", "When forces on an object are balanced, the resultant force is zero. Its motion does not change: it may remain still or continue at constant velocity. An unbalanced resultant force causes acceleration, which means a change in velocity."),
            ("3. Friction and air resistance", "Friction acts between surfaces in contact and usually opposes their relative motion. Air resistance is a type of drag that acts against movement through air. These forces can slow moving objects and transfer energy to the surroundings.")
        ],
        "example": "A book resting on a table has gravity pulling down and a support force pushing up. If these forces balance, the book stays at rest.",
        "quiz": [
            {"q":"What is the unit of force?","choices":["Joule","Watt","Newton","Metre"],"answer":"Newton","why":"Force is measured in newtons, symbol N."},
            {"q":"What happens when the resultant force on an object is zero?","choices":["It must speed up","Its motion does not change","It must move in a circle","It disappears"],"answer":"Its motion does not change","why":"Zero resultant force means no acceleration."},
            {"q":"Which force opposes motion between surfaces in contact?","choices":["Gravity","Magnetism","Friction","Upthrust"],"answer":"Friction","why":"Friction acts between surfaces and resists their relative movement."},
            {"q":"A force causes an object to accelerate. What does this mean?","choices":["Its velocity changes","Its mass vanishes","Its temperature must fall","Its size doubles"],"answer":"Its velocity changes","why":"Acceleration is the rate of change of velocity."}
        ]
    },
    "Ecosystems and food webs": {
        "subject": "Science", "level": "Foundations",
        "year_level": "Year 6",
        "goals": ["Define ecosystem terms", "Trace energy through food chains", "Explain the importance of biodiversity"],
        "sections": [
            ("1. Ecosystems", "An ecosystem includes living organisms and the non-living parts of their environment, interacting in an area. Organisms may depend on one another for food, shelter, pollination and other resources."),
            ("2. Food chains and food webs", "A food chain shows one pathway of energy transfer. Producers, such as green plants, make their own food. Consumers obtain energy by eating other organisms. A food web connects many food chains in an ecosystem."),
            ("3. Balance and biodiversity", "Biodiversity is the variety of living things in an area. Changes to one population can affect others in a food web. Greater biodiversity can help ecosystems remain resilient when conditions change.")
        ],
        "example": "Grass → grasshopper → frog → snake. The arrows show the direction energy is transferred, from the food to the organism that eats it.",
        "quiz": [
            {"q":"Which organism is usually a producer in a land food chain?","choices":["Grass","Frog","Snake","Eagle"],"answer":"Grass","why":"Green plants make their own food using photosynthesis."},
            {"q":"What does an arrow in a food chain show?","choices":["Where an animal lives","The direction of energy transfer","The age of an organism","The size of a population"],"answer":"The direction of energy transfer","why":"The arrow points from the organism being eaten to the organism receiving the energy."},
            {"q":"What is biodiversity?","choices":["The amount of rainfall","The variety of living things","The speed of wind","The number of rocks"],"answer":"The variety of living things","why":"Biodiversity describes the variety of life in an area."},
            {"q":"What is a food web?","choices":["One simple food chain","A network of connected food chains","A list of habitats","A type of plant root"],"answer":"A network of connected food chains","why":"Food webs show the many feeding relationships within an ecosystem."}
        ]
    },
    "Reading comprehension: inference and evidence": {
        "subject": "English", "level": "Intermediate",
        "year_level": "Year 7",
        "goals": ["Distinguish explicit and implied meaning", "Make evidence-based inferences", "Explain how details support an interpretation"],
        "sections": [
            ("1. Reading between the lines", "An inference is a conclusion drawn from clues in a text and what the reader already knows. Authors do not always state every idea directly, so readers combine details to work out what is suggested."),
            ("2. Find precise evidence", "A strong inference is supported by specific words, actions or details. Avoid guessing based only on personal opinion. Select the smallest useful piece of evidence that supports your interpretation."),
            ("3. Explain your reasoning", "State your inference, identify the textual clue and explain the connection. A useful structure is: 'This suggests… because the text describes…'. More than one interpretation may be reasonable if each is supported by evidence.")
        ],
        "example": "Text: 'Mia checked the clock for the third time and tightened her grip on the folder.' Inference: Mia may be nervous or worried about an upcoming event. The repeated clock-checking and tight grip are clues.",
        "quiz": [
            {"q":"What is an inference?","choices":["A direct quotation","A conclusion based on clues and knowledge","A list of characters","The title of a text"],"answer":"A conclusion based on clues and knowledge","why":"Readers combine textual evidence with what they know to infer meaning."},
            {"q":"Which is the strongest support for an inference?","choices":["A specific detail from the text","A guess with no explanation","An unrelated personal story","The longest sentence"],"answer":"A specific detail from the text","why":"Specific evidence makes an interpretation more convincing."},
            {"q":"A character quietly closes a book and puts it away when footsteps approach. What might this suggest?","choices":["They may be hiding what they are reading","They are definitely asleep","They have finished every book","The room is outdoors"],"answer":"They may be hiding what they are reading","why":"The character's action provides a clue, though context could support other interpretations."},
            {"q":"What should an explanation do after presenting evidence?","choices":["Ignore the evidence","Explain how the detail supports the inference","Introduce a new unrelated topic","Repeat the question"],"answer":"Explain how the detail supports the inference","why":"Reasoning connects the clue to the conclusion."}
        ]
    },
    "Persuasive writing: building an argument": {
        "subject": "English", "level": "Intermediate",
        "year_level": "Year 8",
        "goals": ["Write a clear contention", "Develop arguments with evidence", "Use persuasive techniques responsibly"],
        "sections": [
            ("1. Establish your contention", "A contention is the main position you want your reader to accept. Make it clear and specific. For example: 'Schools should provide more shaded outdoor spaces' gives a focused position that can be supported with reasons."),
            ("2. Develop strong arguments", "Each body paragraph should develop one main reason. Explain the reason, add relevant evidence or an example, and show why it matters. Addressing a counterargument fairly can make your overall case more convincing."),
            ("3. Choose persuasive language", "Persuasive techniques include rhetorical questions, inclusive language, emotive language and carefully selected facts. Use them to clarify and strengthen sound reasoning rather than to mislead or exaggerate.")
        ],
        "example": "Contention: Schools should provide more shaded outdoor spaces. Reason: Shade makes outdoor areas more comfortable in hot weather. Evidence: A school could record temperatures in shaded and unshaded areas to support its proposal.",
        "quiz": [
            {"q":"What is a contention?","choices":["The writer's main position","A paragraph's final punctuation","A list of sources","A character description"],"answer":"The writer's main position","why":"A contention states the central argument the writer wants to support."},
            {"q":"What should a body paragraph mainly develop?","choices":["Several unrelated ideas","One clear supporting reason","Only a rhetorical question","A new contention each sentence"],"answer":"One clear supporting reason","why":"Focused paragraphs make arguments easier to follow."},
            {"q":"Which is an example of inclusive language?","choices":["We can improve our local environment","You are always wrong","Nobody should care","That is unrelated"],"answer":"We can improve our local environment","why":"The word 'we' invites the audience to feel included."},
            {"q":"Why should a writer use evidence?","choices":["To make the page longer","To support and strengthen a claim","To avoid explaining ideas","To replace the contention"],"answer":"To support and strengthen a claim","why":"Relevant evidence gives readers a reason to trust the argument."}
        ]
    }

}

# Keep the existing lesson dictionary interface while loading reviewed external tracks.
LESSONS = load_curriculum(LESSONS)

if "page" not in st.session_state: st.session_state.page = "Dashboard"
if "exam_index" not in st.session_state: st.session_state.exam_index = 0
if "exam_score" not in st.session_state: st.session_state.exam_score = 0
if "exam_answers" not in st.session_state: st.session_state.exam_answers = []
if "exam_active" not in st.session_state: st.session_state.exam_active = False
if "tutor_messages" not in st.session_state: st.session_state.tutor_messages = []
if "completed_lessons" not in st.session_state: st.session_state.completed_lessons = []
if "lesson_quiz_results" not in st.session_state: st.session_state.lesson_quiz_results = {}
if "quiz_history" not in st.session_state: st.session_state.quiz_history = []
if "exam_history" not in st.session_state: st.session_state.exam_history = []
if "xp" not in st.session_state: st.session_state.xp = 0
if "activity_dates" not in st.session_state: st.session_state.activity_dates = []
if "profile_name" not in st.session_state: st.session_state.profile_name = browser_profile_name or "Learner"
if "study_plans" not in st.session_state: st.session_state.study_plans = {}
if "exam_recorded" not in st.session_state: st.session_state.exam_recorded = False
if "auth_screen" not in st.session_state: st.session_state.auth_screen = False
if "learner_year" not in st.session_state: st.session_state.learner_year = ""
if "learner_age_range" not in st.session_state: st.session_state.learner_age_range = ""
if "learner_region" not in st.session_state: st.session_state.learner_region = "Australia"
if "diagnostic_results" not in st.session_state: st.session_state.diagnostic_results = {}
if "diagnostic_complete" not in st.session_state: st.session_state.diagnostic_complete = False
if "diagnostic_stage" not in st.session_state: st.session_state.diagnostic_stage = 1
if "diagnostic_initial_results" not in st.session_state: st.session_state.diagnostic_initial_results = {}
if "diagnostic_followups" not in st.session_state: st.session_state.diagnostic_followups = {}
if "diagnostic_attempt" not in st.session_state: st.session_state.diagnostic_attempt = 0
if "tournament_active" not in st.session_state: st.session_state.tournament_active = False
if "tournament_questions" not in st.session_state: st.session_state.tournament_questions = []
if "tournament_subject" not in st.session_state: st.session_state.tournament_subject = "Mixed subjects"
if "tournament_started_at" not in st.session_state: st.session_state.tournament_started_at = 0.0
if "tournament_attempt" not in st.session_state: st.session_state.tournament_attempt = 0
if "tournament_history" not in st.session_state: st.session_state.tournament_history = []
if "tournament_last_result" not in st.session_state: st.session_state.tournament_last_result = None


def record_activity():
    today = date.today().isoformat()
    if today not in st.session_state.activity_dates:
        st.session_state.activity_dates.append(today)

def current_streak():
    days = set(st.session_state.activity_dates)
    today = date.today()
    check = today if today.isoformat() in days else today - timedelta(days=1)
    streak = 0
    while check.isoformat() in days:
        streak += 1
        check -= timedelta(days=1)
    return streak

def learner_level(xp):
    return (xp // 100) + 1


NOVA_RANKS = [
    (100, "Bronze III"),
    (500, "Bronze II"),
    (1000, "Bronze I"),
    (2000, "Silver III"),
    (5000, "Silver II"),
    (10000, "Silver I"),
    (20000, "Gold III"),
    (50000, "Gold II"),
    (100000, "Gold I"),
    (200000, "Platinum III"),
    (500000, "Platinum II"),
    (1000000, "Platinum I"),
    (2000000, "Diamond III"),
    (5000000, "Diamond II"),
    (10000000, "Diamond I"),
    (20000000, "Elite III"),
    (50000000, "Elite II"),
    (100000000, "Elite I"),
    (2000000000, "Champion III"),
    (5000000000, "Champion II"),
    (10000000000, "Champion I"),
    (1000000000000, "Unreal III"),
    (2000000000000, "Unreal II"),
    (5000000000000, "Unreal I"),
    (100000000000000, "Infinite"),
]


def rank_details(xp):
    xp = max(0, int(xp))
    current_index = -1
    for index, (threshold, _rank_name) in enumerate(NOVA_RANKS):
        if xp >= threshold:
            current_index = index
        else:
            break

    if current_index < 0:
        next_threshold, next_name = NOVA_RANKS[0]
        return {
            "name": "Unranked",
            "next_name": next_name,
            "next_xp": next_threshold,
            "progress": min(100, (xp / next_threshold) * 100),
        }

    current_threshold, current_name = NOVA_RANKS[current_index]
    if current_index == len(NOVA_RANKS) - 1:
        return {
            "name": current_name,
            "next_name": None,
            "next_xp": None,
            "progress": 100,
        }

    next_threshold, next_name = NOVA_RANKS[current_index + 1]
    progress = ((xp - current_threshold) / (next_threshold - current_threshold)) * 100
    return {
        "name": current_name,
        "next_name": next_name,
        "next_xp": next_threshold,
        "progress": max(0, min(100, progress)),
    }


# --- Supabase account and permanent progress connection ---
SUPABASE_URL = st.secrets.get("SUPABASE_URL", "")
SUPABASE_KEY = st.secrets.get("SUPABASE_KEY", "")
supabase = None
supabase_error = None

try:
    if SUPABASE_URL and SUPABASE_KEY:
        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
except Exception as exc:
    supabase_error = str(exc)

if "auth_access_token" not in st.session_state: st.session_state.auth_access_token = None
if "auth_refresh_token" not in st.session_state: st.session_state.auth_refresh_token = None
if "auth_user_id" not in st.session_state: st.session_state.auth_user_id = None
if "auth_email" not in st.session_state: st.session_state.auth_email = None
if "progress_loaded_user" not in st.session_state: st.session_state.progress_loaded_user = None

def persist_auth_cookie(access_token, refresh_token):
    if not COOKIE_ENCRYPTION_KEY:
        return
    try:
        cipher = Fernet(COOKIE_ENCRYPTION_KEY.encode("utf-8"))
        payload = json.dumps({"access_token": access_token, "refresh_token": refresh_token})
        encrypted = cipher.encrypt(payload.encode("utf-8")).decode("utf-8")
        cookie_controller.set("nova_auth_session", encrypted, max_age=60 * 60 * 24 * 30, secure=COOKIE_SECURE, same_site="lax")
    except Exception:
        pass

def clear_auth_cookie():
    try:
        cookie_controller.remove("nova_auth_session")
    except Exception:
        pass

def set_auth_session(auth_response):
    session = getattr(auth_response, "session", None)
    user = getattr(auth_response, "user", None)
    if session and user:
        st.session_state.auth_access_token = session.access_token
        st.session_state.auth_refresh_token = session.refresh_token
        st.session_state.auth_user_id = user.id
        st.session_state.auth_email = user.email
        st.session_state.auth_screen = False
        persist_auth_cookie(session.access_token, session.refresh_token)
        return True
    return False

if supabase and not st.session_state.auth_access_token and COOKIE_ENCRYPTION_KEY:
    try:
        encrypted_cookie = cookie_controller.get("nova_auth_session")
        if encrypted_cookie:
            cipher = Fernet(COOKIE_ENCRYPTION_KEY.encode("utf-8"))
            saved_tokens = json.loads(cipher.decrypt(encrypted_cookie.encode("utf-8")).decode("utf-8"))
            restored = supabase.auth.set_session(saved_tokens["access_token"], saved_tokens["refresh_token"])
            restored_session = getattr(restored, "session", None)
            restored_user = getattr(restored, "user", None)
            if restored_session and restored_user:
                st.session_state.auth_access_token = restored_session.access_token
                st.session_state.auth_refresh_token = restored_session.refresh_token
                st.session_state.auth_user_id = restored_user.id
                st.session_state.auth_email = restored_user.email
                persist_auth_cookie(restored_session.access_token, restored_session.refresh_token)
    except (InvalidToken, ValueError, KeyError, TypeError):
        clear_auth_cookie()
    except Exception:
        clear_auth_cookie()

if supabase and st.session_state.auth_access_token and st.session_state.auth_refresh_token:
    try:
        restored = supabase.auth.set_session(
            st.session_state.auth_access_token,
            st.session_state.auth_refresh_token
        )
        restored_session = getattr(restored, "session", None)
        restored_user = getattr(restored, "user", None)
        if restored_session:
            st.session_state.auth_access_token = restored_session.access_token
            st.session_state.auth_refresh_token = restored_session.refresh_token
            persist_auth_cookie(restored_session.access_token, restored_session.refresh_token)
        if restored_user:
            st.session_state.auth_user_id = restored_user.id
            st.session_state.auth_email = restored_user.email
    except Exception:
        st.session_state.auth_access_token = None
        st.session_state.auth_refresh_token = None
        st.session_state.auth_user_id = None
        st.session_state.auth_email = None
        st.session_state.progress_loaded_user = None
def save_learner_progress():
    if not supabase or not st.session_state.get("auth_user_id"):
        return
    progress = {
        "completed_lessons": st.session_state.get("completed_lessons", []),
        "lesson_quiz_results": st.session_state.get("lesson_quiz_results", {}),
        "quiz_history": st.session_state.get("quiz_history", []),
        "exam_history": st.session_state.get("exam_history", []),
        "xp": st.session_state.get("xp", 0),
        "activity_dates": st.session_state.get("activity_dates", []),
        "learner_year": st.session_state.get("learner_year", ""),
        "learner_age_range": st.session_state.get("learner_age_range", ""),
        "learner_region": st.session_state.get("learner_region", "Australia"),
        "diagnostic_results": st.session_state.get("diagnostic_results", {}),
        "diagnostic_complete": st.session_state.get("diagnostic_complete", False),
        "diagnostic_stage": st.session_state.get("diagnostic_stage", 1),
        "diagnostic_initial_results": st.session_state.get("diagnostic_initial_results", {}),
        "diagnostic_followups": st.session_state.get("diagnostic_followups", {}),
        "diagnostic_attempt": st.session_state.get("diagnostic_attempt", 0),
        "tournament_history": st.session_state.get("tournament_history", []),
        "study_plans": st.session_state.get("study_plans", {}),
    }
    try:
        supabase.table("learner_progress").upsert({
            "user_id": st.session_state.auth_user_id,
            "profile_name": st.session_state.get("profile_name", "Learner"),
            "progress": progress,
            "updated_at": date.today().isoformat()
        }, on_conflict="user_id").execute()
    except Exception as exc:
        st.warning(f"Progress could not be saved right now. Your current session is still available. Details: {exc}")

def load_learner_progress():
    user_id = st.session_state.get("auth_user_id")
    if not supabase or not user_id or st.session_state.progress_loaded_user == user_id:
        return
    try:
        result = supabase.table("learner_progress").select(
            "profile_name,progress"
        ).eq("user_id", user_id).maybe_single().execute()
        row = result.data
        if row:
            saved = row.get("progress") or {}
            st.session_state.profile_name = row.get("profile_name") or st.session_state.profile_name
            st.session_state.completed_lessons = saved.get("completed_lessons", [])
            st.session_state.lesson_quiz_results = saved.get("lesson_quiz_results", {})
            st.session_state.quiz_history = saved.get("quiz_history", [])
            st.session_state.exam_history = saved.get("exam_history", [])
            st.session_state.xp = saved.get("xp", 0)
            st.session_state.activity_dates = saved.get("activity_dates", [])
            st.session_state.learner_year = saved.get("learner_year", "")
            st.session_state.learner_age_range = saved.get("learner_age_range", "")
            st.session_state.learner_region = saved.get("learner_region", "Australia")
            st.session_state.diagnostic_results = saved.get("diagnostic_results", {})
            st.session_state.diagnostic_complete = saved.get("diagnostic_complete", False)
            st.session_state.diagnostic_stage = saved.get("diagnostic_stage", 1)
            st.session_state.diagnostic_initial_results = saved.get("diagnostic_initial_results", {})
            st.session_state.diagnostic_followups = saved.get("diagnostic_followups", {})
            st.session_state.diagnostic_attempt = saved.get("diagnostic_attempt", 0)
            st.session_state.tournament_history = saved.get("tournament_history", [])
            st.session_state.study_plans = saved.get("study_plans", {})
        st.session_state.progress_loaded_user = user_id
    except Exception as exc:
        st.error(f"Could not load saved progress: {exc}")

if supabase and st.session_state.auth_user_id:
    load_learner_progress()
    # Save the latest state on each rerun, including changes made just before a rerun.
    save_learner_progress()

def show_auth_screen():
    st.markdown('<div style="max-width:260px;margin-bottom:8px"><img src="https://raw.githubusercontent.com/Oshawott0703/nova-learning/main/nova-logo.svg" style="width:100%;height:auto" alt="NOVA — Learn without limits"></div>', unsafe_allow_html=True)
    st.title("Welcome to NOVA")
    st.write("Create an account or sign in to save your learning progress across visits and devices.")
    if not supabase:
        st.error("NOVA cannot connect to the account service right now.")
        if supabase_error:
            st.caption(supabase_error)
        st.info("You can still use NOVA as a guest. Sign-in is only needed for selected features.")
    action = st.radio("Account", ["Log in", "Create account"], horizontal=True)
    with st.form("nova_auth_form"):
        email = st.text_input("Email address")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Continue", use_container_width=True)
    if submitted:
        if not supabase:
            st.error("Sign-in is temporarily unavailable. You can continue using NOVA as a guest.")
        elif not email.strip() or not password:
            st.error("Enter your email address and password.")
        elif len(password) < 8:
            st.error("Please use a password with at least 8 characters.")
        else:
            try:
                if action == "Create account":
                    response = supabase.auth.sign_up({"email": email.strip(), "password": password})
                    if set_auth_session(response):
                        st.session_state.progress_loaded_user = None
                        st.success("Account created. You're signed in!")
                        st.rerun()
                    else:
                        st.success("Account created. Check your email for a confirmation link, then return here and log in.")
                else:
                    response = supabase.auth.sign_in_with_password({"email": email.strip(), "password": password})
                    if set_auth_session(response):
                        st.session_state.progress_loaded_user = None
                        st.rerun()
                    else:
                        st.error("Login could not be completed. Please try again.")
            except Exception as exc:
                st.error(f"Account request failed: {exc}")
    st.caption("Your password is handled by Supabase Authentication and is never stored in NOVA's progress table.")
    if st.button("Continue as guest", use_container_width=True):
        st.session_state.auth_screen = False
        st.session_state.page = "Dashboard"
        st.rerun()

if st.session_state.auth_screen:
    show_auth_screen()
    st.stop()

with st.sidebar:
    st.markdown('<div style="max-width:210px;margin-bottom:10px"><img src="https://raw.githubusercontent.com/Oshawott0703/nova-learning/main/nova-logo.svg" style="width:100%;height:auto" alt="NOVA — Learn without limits"></div>', unsafe_allow_html=True)
    st.markdown("---")
    st.session_state.profile_name = st.text_input("LEARNER PROFILE", value=st.session_state.profile_name, max_chars=30)
    try:
        cookie_controller.set("nova_profile_name", st.session_state.profile_name[:30], max_age=60 * 60 * 24 * 365, secure=COOKIE_SECURE, sameSite="lax")
    except Exception:
        pass
    if st.session_state.get("auth_user_id"):
        save_learner_progress()
    if st.session_state.get("auth_user_id"):
        st.caption(st.session_state.get("auth_email", "Signed in"))
        if st.button("Log out", use_container_width=True):
            try:
                if supabase:
                    supabase.auth.sign_out()
            except Exception:
                pass
            clear_auth_cookie()
            for key in ["auth_access_token", "auth_refresh_token", "auth_user_id", "auth_email", "progress_loaded_user"]:
                st.session_state[key] = None
            st.rerun()
    else:
        st.caption("Guest mode · progress stays in this session")
        if st.button("Sign in / Create account", use_container_width=True):
            st.session_state.auth_screen = True
            st.rerun()
    current_rank = rank_details(st.session_state.xp)
    st.caption(f"🏆 {st.session_state.xp:,} XP · {current_rank['name']}")
    st.markdown("---")
    pages = ["Dashboard","Learner Setup","Curriculum","Discover","Lessons & Quizzes","My Learning","AI Tutor","Exam Centre","Achievements","Tournaments","My Progress"]
    selected = st.radio("WORKSPACE", pages, index=pages.index(st.session_state.page), label_visibility="visible")
    st.session_state.page = selected
    st.markdown("---")
    st.markdown('<div class="small-note">NOVA EDUCATION PLATFORM<br>Australia first · Open to everyone</div>', unsafe_allow_html=True)

def heading(kicker, title, subtitle):
    st.markdown(f'<div class="eyebrow">{kicker}</div><h1>{title}</h1><p class="muted">{subtitle}</p>', unsafe_allow_html=True)

def local_tutor_reply(prompt):
    p = prompt.lower()
    if any(x in p for x in ["hello","hi","hey"]): return "Hi! What are you learning today? I can explain concepts, create a short revision plan, or help you work through a practice question."
    if "fraction" in p: return "A fraction represents part of a whole. The top number (numerator) tells you how many parts you have; the bottom number (denominator) tells you how many equal parts make the whole. For example, 3/4 means 3 out of 4 equal parts."
    if any(x in p for x in ["photosynthesis","plant"]): return "Photosynthesis is the process plants use to make glucose. They use light energy, water and carbon dioxide, and release oxygen. A simple summary is: carbon dioxide + water + light energy → glucose + oxygen."
    if any(x in p for x in ["algebra","equation"]): return "In algebra, a variable is a symbol representing an unknown number. To solve an equation, use inverse operations on both sides. For example, if x + 4 = 9, subtract 4 from both sides to get x = 5."
    if any(x in p for x in ["study","revise","revision"]): return "Try a focused study cycle: choose one small goal, review the key idea, answer a few questions without notes, then check and correct your work. Finish by writing down one thing to revisit."
    return "I can help with a range of school topics. Try asking me to explain a concept, solve a maths example step by step, or make a short revision plan. This starter tutor uses built-in responses and does not yet connect to a live AI service."

page = st.session_state.page
protected_pages = ["AI Tutor", "Exam Centre", "Achievements", "Tournaments"]
if page in protected_pages and not st.session_state.get("auth_user_id"):
    st.markdown('<div class="hero"><div class="eyebrow">NOVA ACCOUNT</div><h1>Sign in to continue</h1><p class="muted">You can explore NOVA without an account. Sign in is only required for AI Tutor, Exam Centre, Achievements and Tournaments.</p></div>', unsafe_allow_html=True)
    if page == "Tournaments":
        st.info("Tournaments are currently in progress. Sign in to be ready when they launch.")
    else:
        st.write(f"**{page}** is available to signed-in learners.")
    left, right = st.columns(2)
    with left:
        if st.button("Sign in / Create account", use_container_width=True):
            st.session_state.auth_screen = True
            st.rerun()
    with right:
        if st.button("Back to Dashboard", use_container_width=True):
            st.session_state.page = "Dashboard"
            st.rerun()
    st.stop()

if page == "Exam Centre" and st.session_state.get("auth_user_id") and not st.session_state.get("diagnostic_complete"):
    st.markdown('<div class="hero"><div class="eyebrow">DIAGNOSTIC REQUIRED</div><h1>Complete your starting assessment</h1><p class="muted">Complete the five-subject diagnostic before starting exam practice so NOVA can recommend the right level.</p></div>', unsafe_allow_html=True)
    if st.button("Open Learner Setup", type="primary", key="exam_diagnostic_gate"):
        st.session_state.page = "Learner Setup"
        st.rerun()
    st.stop()

if page == "Learner Setup":
    heading("PERSONALISED LEARNING", "Set up your learning profile", "Tell NOVA where you are in your learning journey. Your year level helps us choose an appropriate starting point.")
    st.markdown('<div class="panel"><b>Your learning context</b><p class="muted">Choose your current school year. Age is only a guide, not a test or a restriction — learners follow different paths.</p></div>', unsafe_allow_html=True)
    with st.form("nova_learner_profile"):
        year_options = ["Choose your year level"] + YEAR_LEVELS
        current_year = st.session_state.learner_year
        year_index = year_options.index(current_year) if current_year in year_options else 0
        selected_year = st.selectbox("Current school year", year_options, index=year_index)
        age_options = ["Choose an age range"] + AGE_RANGES
        age_index = age_options.index(st.session_state.learner_age_range) if st.session_state.learner_age_range in age_options else 0
        selected_age = st.selectbox("Age range (optional)", age_options, index=age_index)
        region = st.selectbox("Region", ["Australia", "International"], index=0 if st.session_state.learner_region == "Australia" else 1)
        profile_saved = st.form_submit_button("Save learning profile", use_container_width=True)
    if profile_saved:
        if selected_year == "Choose your year level":
            st.error("Choose your current school year to continue.")
        else:
            if selected_year != st.session_state.learner_year:
                st.session_state.diagnostic_complete = False
                st.session_state.diagnostic_stage = 1
                st.session_state.diagnostic_results = {}
                st.session_state.diagnostic_initial_results = {}
                st.session_state.diagnostic_followups = {}
                st.session_state.diagnostic_attempt += 1
            st.session_state.learner_year = selected_year
            st.session_state.learner_age_range = "" if selected_age == "Choose an age range" else selected_age
            st.session_state.learner_region = region
            save_learner_progress()
            st.success(f"Profile saved for {selected_year}. Next, complete the five-subject diagnostic.")
            st.rerun()

    if st.session_state.learner_year:
        st.markdown("---")
        if not st.session_state.get("auth_user_id"):
            st.markdown('<div class="panel"><div class="eyebrow">ACCOUNT REQUIRED</div><h3>Create an account before your diagnostic</h3><p class="muted">Your diagnostic results and personalised learning plan need a saved learner profile.</p></div>', unsafe_allow_html=True)
            if st.button("Create account / Sign in to begin diagnostic", type="primary", use_container_width=True, key="diagnostic_account_gate"):
                st.session_state.auth_screen = True
                st.rerun()
            st.stop()
        heading("STARTING-POINT CHECK", "Five-subject diagnostic", "Answer these short questions without looking anything up. This is a starting snapshot, not a graded exam.")
        st.caption(f"Selected level: {st.session_state.learner_year} · {st.session_state.learner_region} curriculum context")
        if not st.session_state.diagnostic_complete:
            diagnostic_band = diagnostic_band_for_year(st.session_state.learner_year)
            band_order = list(DIAGNOSTIC_LEVEL_BANDS.keys())

            if st.session_state.diagnostic_stage == 1:
                st.caption(f"Stage 1 of 2 · {diagnostic_band} pathway · 4 questions per subject")
                with st.form("nova_five_subject_diagnostic"):
                    responses = {}
                    for subject in DIAGNOSTIC_SUBJECTS:
                        st.markdown(f"### {subject}")
                        for q_index, question in enumerate(DIAGNOSTIC_QUESTIONS_BY_BAND[diagnostic_band][subject]):
                            key = f"diag_stage1_{st.session_state.diagnostic_attempt}_{subject}_{q_index}"
                            responses[(subject, q_index)] = st.radio(
                                f"{q_index + 1}. {question['q']}",
                                question["choices"],
                                index=None,
                                key=key
                            )
                    submitted = st.form_submit_button("Submit first stage", use_container_width=True)

                if submitted:
                    unanswered = [
                        subject for subject in DIAGNOSTIC_SUBJECTS
                        for i in range(len(DIAGNOSTIC_QUESTIONS_BY_BAND[diagnostic_band][subject]))
                        if responses[(subject, i)] is None
                    ]
                    if unanswered:
                        st.error("Please answer every question before submitting.")
                    else:
                        initial_results = {}
                        followups = {}
                        for subject in DIAGNOSTIC_SUBJECTS:
                            answers = []
                            for i, question in enumerate(DIAGNOSTIC_QUESTIONS_BY_BAND[diagnostic_band][subject]):
                                chosen = responses[(subject, i)]
                                answers.append({
                                    "topic": question["topic"],
                                    "correct": chosen == question["answer"],
                                    "chosen": chosen,
                                    "answer": question["answer"],
                                    "why": diagnostic_explanation(subject, question),
                                    "stage": 1
                                })
                            score = sum(1 for item in answers if item["correct"])
                            initial_results[subject] = {
                                "score": score,
                                "total": len(answers),
                                "topics": answers
                            }

                            # Strong first-stage performance triggers a harder follow-up;
                            # low performance triggers a foundation follow-up.
                            current_index = band_order.index(diagnostic_band)
                            if score >= 3 and current_index < len(band_order) - 1:
                                target_index = current_index + 1
                            elif score <= 1 and current_index > 0:
                                target_index = current_index - 1
                            else:
                                # At the edge of the available bank, keep the result provisional
                                # rather than sending a learner in the wrong difficulty direction.
                                continue

                            target_band = band_order[target_index]
                            followups[subject] = {
                                "band": target_band,
                                "questions": DIAGNOSTIC_QUESTIONS_BY_BAND[target_band][subject][:2]
                            }

                        st.session_state.diagnostic_initial_results = initial_results
                        st.session_state.diagnostic_followups = followups
                        if followups:
                            st.session_state.diagnostic_stage = 2
                        else:
                            st.session_state.diagnostic_results = {
                                subject: {
                                    "score": data["score"],
                                    "total": data["total"],
                                    "accuracy": round(data["score"] / data["total"] * 100) if data["total"] else 0,
                                    "topics": data["topics"],
                                    "recommended_band": diagnostic_band,
                                    "placement_note": diagnostic_placement_note(round(data["score"] / data["total"] * 100) if data["total"] else 0)
                                }
                                for subject, data in initial_results.items()
                            }
                            st.session_state.diagnostic_complete = True
                        save_learner_progress()
                        st.rerun()

            else:
                st.caption("Stage 2 of 2 · Adaptive follow-up · NOVA selected these questions from your first-stage answers")
                with st.form("nova_adaptive_diagnostic"):
                    followup_responses = {}
                    for subject in DIAGNOSTIC_SUBJECTS:
                        if subject not in st.session_state.diagnostic_followups:
                            continue
                        followup = st.session_state.diagnostic_followups[subject]
                        st.markdown(f"### {subject} · {followup['band']}")
                        for q_index, question in enumerate(followup["questions"]):
                            key = f"diag_stage2_{st.session_state.diagnostic_attempt}_{subject}_{q_index}"
                            followup_responses[(subject, q_index)] = st.radio(
                                f"{q_index + 1}. {question['q']}",
                                question["choices"],
                                index=None,
                                key=key
                            )
                    followup_submitted = st.form_submit_button("Submit adaptive follow-up", use_container_width=True)

                if followup_submitted:
                    unanswered = [
                        subject for subject, followup in st.session_state.diagnostic_followups.items()
                        for i in range(len(followup["questions"]))
                        if followup_responses[(subject, i)] is None
                    ]
                    if unanswered:
                        st.error("Please answer every follow-up question before submitting.")
                    else:
                        final_results = {}
                        for subject in DIAGNOSTIC_SUBJECTS:
                            initial = st.session_state.diagnostic_initial_results[subject]
                            combined_topics = list(initial["topics"])
                            followup_score = 0
                            followup = st.session_state.diagnostic_followups.get(subject)
                            if followup:
                                for i, question in enumerate(followup["questions"]):
                                    chosen = followup_responses[(subject, i)]
                                    correct = chosen == question["answer"]
                                    followup_score += int(correct)
                                    combined_topics.append({
                                        "topic": question["topic"],
                                        "correct": correct,
                                        "chosen": chosen,
                                        "answer": question["answer"],
                                        "why": diagnostic_explanation(subject, question),
                                        "stage": 2
                                    })
                            total_score = initial["score"] + followup_score
                            total_questions = len(combined_topics)
                            accuracy = round(total_score / total_questions * 100) if total_questions else 0
                            placement_note = diagnostic_placement_note(accuracy)
                            recommended_band = diagnostic_band
                            if followup:
                                current_band_index = band_order.index(diagnostic_band)
                                followup_band_index = band_order.index(followup["band"])
                                if followup_band_index > current_band_index and followup_score == len(followup["questions"]):
                                    recommended_band = followup["band"]
                                elif followup_band_index < current_band_index and followup_score == 0:
                                    recommended_band = followup["band"]
                            final_results[subject] = {
                                "score": total_score,
                                "total": total_questions,
                                "accuracy": accuracy,
                                "initial_score": initial["score"],
                                "followup_score": followup_score,
                                "followup_total": len(followup["questions"]) if followup else 0,
                                "followup_band": followup["band"] if followup else "",
                                "recommended_band": recommended_band,
                                "topics": combined_topics,
                                "placement_note": placement_note
                            }
                        st.session_state.diagnostic_results = final_results
                        st.session_state.diagnostic_complete = True
                        save_learner_progress()
                        record_activity()
                        st.rerun()

        else:
            st.markdown('<div class="eyebrow">YOUR STARTING PROFILE</div><h2>Diagnostic results</h2>', unsafe_allow_html=True)
            result_cols = st.columns(5)
            for col, subject in zip(result_cols, DIAGNOSTIC_SUBJECTS):
                result = st.session_state.diagnostic_results.get(subject, {})
                with col:
                    st.metric(subject, f"{result.get('score', 0)}/{result.get('total', 0)}", f"{result.get('accuracy', 0)}%")
            for subject in DIAGNOSTIC_SUBJECTS:
                result = st.session_state.diagnostic_results.get(subject, {})
                topics = result.get("topics", [])
                strengths = [item["topic"] for item in topics if item["correct"]]
                focus = [item["topic"] for item in topics if not item["correct"]]
                with st.expander(f"{subject} · {result.get('accuracy', 0)}% starting accuracy", expanded=True):
                    st.write("**Recommended learning band:** " + result.get("recommended_band", diagnostic_band_for_year(st.session_state.learner_year)))
                    st.write("**Placement guidance:** " + result.get("placement_note", "Use this as a starting point, not a formal grade."))
                    st.write("**Topics to build on:** " + (", ".join(strengths) if strengths else "Keep practising the fundamentals in this subject."))
                    st.write("**Suggested focus:** " + (", ".join(focus) if focus else "Try more challenging questions to confirm your level."))
                    if result.get("followup_total", 0):
                        st.caption(f"Adaptive follow-up: {result['followup_score']}/{result['followup_total']} questions in {result['followup_band']}.")
                    with st.expander("Review answers and explanations"):
                        for item in topics:
                            status = "Correct" if item["correct"] else "Review"
                            st.markdown(f"**{status} · {item['topic']}**")
                            if not item["correct"]:
                                st.write(f"Your answer: {item['chosen']}")
                            st.write(f"Correct answer: {item['answer']}")
                            st.write(item.get("why", "Review this concept and try a related question."))
                    if focus:
                        st.markdown("**Recommended next steps**")
                        for topic in focus:
                            recommendations = find_lessons_for_topic(subject, topic)
                            if recommendations:
                                for lesson_title in recommendations:
                                    st.caption(f"{topic} · Published lesson")
                                    if st.button(f"Start: {lesson_title}", key=f"diag_recommend_{subject}_{topic}_{lesson_title}", use_container_width=True):
                                        st.session_state.lesson_subject_filter = subject
                                        st.session_state.selected_lesson = lesson_title
                                        st.session_state.page = "Lessons & Quizzes"
                                        st.rerun()
                            else:
                                st.caption(f"{topic} · No directly matched lesson published yet — this topic remains on your learning plan.")
            st.info("These results are a learning guide, not a formal grade or definitive measure of ability. NOVA uses your first-stage answers to select a more foundational or challenging follow-up for each subject.")
            if st.button("Retake diagnostic", use_container_width=False):
                st.session_state.diagnostic_complete = False
                st.session_state.diagnostic_stage = 1
                st.session_state.diagnostic_results = {}
                st.session_state.diagnostic_initial_results = {}
                st.session_state.diagnostic_followups = {}
                st.session_state.diagnostic_attempt += 1
                st.rerun()
    else:
        st.info("Save your year level above to unlock your diagnostic.")
    st.markdown("---")
    st.caption("NOVA stores your selected year, optional age range and learning results with your progress when you are signed in. Guest information stays in this browser session.")
elif page == "Dashboard":
    st.markdown(
        f'<div class="eyebrow">YOUR LEARNING SPACE</div>'
        f'<h1>Good to have you here, {st.session_state.profile_name}.</h1>'
        '<p class="muted">A focused place to build knowledge, practise skills and keep moving forward.</p>',
        unsafe_allow_html=True
    )
    st.markdown("---")
    m1, m2, m3, m4 = st.columns(4)
    dashboard_rank = rank_details(st.session_state.xp)
    for col, number, label in [
        (m1, dashboard_rank["name"], "CURRENT RANK"),
        (m2, f"{st.session_state.xp:,}", "TOTAL XP"),
        (m3, str(len(st.session_state.completed_lessons)), "LESSONS COMPLETED"),
        (m4, str(current_streak()), "DAY STREAK"),
    ]:
        with col:
            st.markdown(
                f'<div style="padding:0 0 1rem;border-bottom:1px solid var(--nova-line)">'
                f'<div class="eyebrow">{label}</div><div class="metric">{number}</div></div>',
                unsafe_allow_html=True
            )
    st.write("")
    st.markdown('<div class="eyebrow">YOUR NEXT STEP</div>', unsafe_allow_html=True)
    setup_label = f"{st.session_state.learner_year} profile" if st.session_state.learner_year else "Personalise your learning"
    setup_description = "Your five-subject starting profile is ready." if st.session_state.diagnostic_complete else "Set your year level and find your starting point across all five subjects."
    st.markdown(
        f'<div class="panel" style="display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap;margin-bottom:1.2rem">'
        f'<div><div class="eyebrow">LEARNER SETUP · {setup_label.upper()}</div><div style="font-weight:650;margin:.3rem 0">{setup_description}</div></div></div>',
        unsafe_allow_html=True
    )
    if st.button("Open learner setup", key="dashboard_learner_setup"):
        st.session_state.page = "Learner Setup"
        st.rerun()
    left, right = st.columns([1.25, 1], gap="large")
    with left:
        st.markdown(
            '<div class="panel">'
            '<div class="eyebrow">LEARNING PATHWAYS</div>'
            '<h2>Make progress, one lesson at a time.</h2>'
            '<p class="muted">Explore clear explanations, practical examples and short quizzes across core subjects.</p>'
            '</div>',
            unsafe_allow_html=True
        )
        if st.button("Browse lessons", key="dashboard_lessons"):
            st.session_state.page = "Lessons & Quizzes"
            st.rerun()
    with right:
        st.markdown(
            '<div class="panel">'
            '<div class="eyebrow">EXAM PREPARATION</div>'
            '<h2>Prepare with purpose.</h2>'
            '<p class="muted">Build confidence with original practice questions and learn from each answer.</p>'
            '<p class="small-note">NOVA Exam Centre · Australia first</p>'
            '</div>',
            unsafe_allow_html=True
        )
        if st.button("Explore Exam Centre", key="dashboard_exam"):
            st.session_state.page = "Exam Centre"
            st.rerun()
    st.markdown("---")
    st.markdown('<div class="eyebrow">EXPLORE NOVA</div><h2>Choose where to go next</h2>', unsafe_allow_html=True)
    quick = st.columns(3)
    for col, name, description, target in [
        (quick[0], "Discover", "Explore subjects and skills", "Discover"),
        (quick[1], "My Learning", "Return to your learning activity", "My Learning"),
        (quick[2], "My Progress", "Review your learning journey", "My Progress"),
    ]:
        with col:
            st.markdown(
                f'<div style="padding:1rem 0;border-top:1px solid var(--nova-line)">'
                f'<h3>{name}</h3><p class="muted">{description}</p></div>',
                unsafe_allow_html=True
            )
            if st.button(f"Open {name}", key=f"dashboard_{target}"):
                st.session_state.page = target
                st.rerun()
elif page == "Curriculum":
    heading("NOVA CURRICULUM", "The learning roadmap", "A structured pathway from Prep to Year 12 across five subject areas.")
    st.markdown('<div class="eyebrow">YOUR PERSONAL IMPROVEMENT ROADMAP</div><h2>Build towards your best results</h2>', unsafe_allow_html=True)
    if not st.session_state.get("auth_user_id"):
        st.info("Create a NOVA account to save your diagnostic results, lessons and personal improvement plans.")
        if st.button("Create account / Sign in", key="curriculum_account_prompt"):
            st.session_state.auth_screen = True
            st.rerun()
    elif not st.session_state.get("diagnostic_complete"):
        st.info("Complete the five-subject diagnostic in Learner Setup to unlock your personalised roadmap.")
        if st.button("Start your diagnostic", key="curriculum_diagnostic_prompt"):
            st.session_state.page = "Learner Setup"
            st.rerun()
    else:
        roadmap_cols = st.columns(2)
        for idx, subject in enumerate(DIAGNOSTIC_SUBJECTS):
            subject_result = st.session_state.diagnostic_results.get(subject, {})
            subject_topics = subject_result.get("topics", [])
            focus_topics = [item.get("topic", "Core skills") for item in subject_topics if not item.get("correct")]
            strength_topics = [item.get("topic", "Core skills") for item in subject_topics if item.get("correct")]
            with roadmap_cols[idx % 2]:
                with st.container(border=True):
                    st.markdown(f"**{subject}**")
                    st.progress(max(0, min(100, int(subject_result.get("accuracy", 0)))), text=f"{subject_result.get('accuracy', 0)}% diagnostic accuracy")
                    if focus_topics:
                        st.write("**Priority skills:** " + ", ".join(dict.fromkeys(focus_topics)))
                        st.caption("Next: review the matching lesson, practise each priority skill, then complete a fresh knowledge check.")
                    else:
                        st.write("**Current strength:** Your diagnostic answers were correct across the sampled topics.")
                        st.caption("Next: extend your learning with harder problems and explain your reasoning.")
    st.markdown("---")
    available_by_subject = {subject: sum(1 for lesson in LESSONS.values() if lesson.get("subject") == subject) for subject in DIAGNOSTIC_SUBJECTS}
    total_available = sum(available_by_subject.values())
    total_target = CURRICULUM_TARGET_PER_SUBJECT * len(DIAGNOSTIC_SUBJECTS)
    overview = st.columns(3)
    overview[0].metric("Subjects", len(DIAGNOSTIC_SUBJECTS))
    overview[1].metric("Year levels", len(YEAR_LEVELS))
    overview[2].metric("Long-term target", f"{total_target:,} lessons")
    st.markdown("---")
    st.markdown('<div class="eyebrow">SUBJECT PATHWAYS</div><h2>Five connected learning journeys</h2>', unsafe_allow_html=True)
    for subject in DIAGNOSTIC_SUBJECTS:
        count = available_by_subject[subject]
        progress = min(100, round(count / CURRICULUM_TARGET_PER_SUBJECT * 100))
        with st.container(border=True):
            top = st.columns([2, 1])
            with top[0]:
                st.subheader(subject)
                st.caption(" · ".join(SUBJECT_STRANDS[subject]))
            with top[1]:
                st.metric("Available now", f"{count} / {CURRICULUM_TARGET_PER_SUBJECT}")
            st.progress(progress, text=f"{progress}% of the 200-lesson target currently published")
            st.caption("The remaining lessons are planned curriculum capacity, not published content yet.")
    st.markdown("---")
    st.markdown('<div class="eyebrow">YEAR-LEVEL FRAMEWORK</div><h2>Prep to Year 12</h2>', unsafe_allow_html=True)
    chosen_subject = st.selectbox("Explore subject structure", DIAGNOSTIC_SUBJECTS, key="curriculum_subject")
    chosen_year = st.selectbox("Choose a year level", YEAR_LEVELS, key="curriculum_year")
    st.markdown(f"**{chosen_year} · {chosen_subject}**")
    st.write("Core strands in this pathway:")
    for strand in SUBJECT_STRANDS[chosen_subject]:
        st.markdown(f"- {strand}")
    st.caption(f"Planning allocation: approximately {YEAR_LESSON_TARGETS[chosen_year]} lessons for this year level. Actual lesson availability will grow in reviewed batches.")
    st.markdown("---")
    if st.session_state.learner_year:
        st.info(f"Your selected level is {st.session_state.learner_year}. The curriculum roadmap is designed to help build an appropriate pathway as more year-specific lessons are published.")
    else:
        st.info("Set your school year in Learner Setup to establish your starting point.")
    if st.button("Open Learner Setup", key="curriculum_setup"):
        st.session_state.page = "Learner Setup"
        st.rerun()
elif page == "Discover":
    heading("EXPLORE","Discover","Choose a subject, explore what is available and build your next skill.")
    subject_catalog = [
        ("01", "Mathematics", "Number, fractions, algebra, geometry and problem solving", "Build confidence with mathematical ideas and clear worked examples."),
        ("02", "Science", "Biology, chemistry, physics and scientific thinking", "Understand how the world works through core scientific concepts."),
        ("03", "English", "Reading, writing, vocabulary and comprehension", "Strengthen communication, paragraph structure and reading skills."),
        ("04", "Reasoning", "Critical, verbal, numerical and abstract reasoning", "Develop the thinking skills used in complex problems and assessments."),
        ("05", "Digital Technology", "Digital systems, data, algorithms and programming", "Build practical digital literacy, computational thinking and responsible technology skills."),
    ]
    available_subjects = {lesson["subject"] for lesson in LESSONS.values()}
    st.markdown(
        '<div style="display:flex;gap:24px;flex-wrap:wrap;padding:1rem 0 1.4rem;border-bottom:1px solid var(--nova-line);margin-bottom:1.5rem">'
        '<div><div class="eyebrow">SUBJECTS</div><div class="metric">05</div></div>'
        '<div><div class="eyebrow">LESSONS AVAILABLE</div><div class="metric">' + str(len(LESSONS)) + '</div></div>'
        '<div style="align-self:center;max-width:360px"><p class="muted" style="margin:0">Start with a subject that interests you. New lessons and pathways will be added over time.</p></div>'
        '</div>',
        unsafe_allow_html=True
    )
    st.markdown('<div class="eyebrow">SUBJECT LIBRARY</div><h2>Explore a field of learning</h2>', unsafe_allow_html=True)
    subject_columns = st.columns(2, gap="large")
    for index, (number, title, description, detail) in enumerate(subject_catalog):
        with subject_columns[index % 2]:
            is_available = title in available_subjects
            status = "LESSONS AVAILABLE" if is_available else "IN DEVELOPMENT"
            status_color = "var(--nova-cyan)" if is_available else "var(--nova-muted)"
            st.markdown(
                f'<div class="panel" style="margin-bottom:1rem;min-height:190px">'
                f'<div style="display:flex;justify-content:space-between;align-items:center;gap:12px">'
                f'<span class="eyebrow">{number} / 05</span>'
                f'<span style="font-size:.65rem;font-weight:700;letter-spacing:.1em;color:{status_color}">{status}</span>'
                f'</div>'
                f'<h2 style="margin-top:1.15rem">{title}</h2>'
                f'<p class="muted">{description}</p>'
                f'<p class="small-note">{detail}</p>'
                f'</div>',
                unsafe_allow_html=True
            )
            if is_available:
                if st.button("Explore " + title, key="discover_" + title, use_container_width=True):
                    st.session_state.page = "Lessons & Quizzes"
                    st.rerun()
            else:
                st.button("Content in development", key="discover_pending_" + title, disabled=True, use_container_width=True)
    st.markdown("---")
    st.markdown('<div class="eyebrow">KEEP LEARNING</div><h2>Continue from here</h2><p class="muted">Open the lesson library to choose a topic and work through it at your own pace.</p>', unsafe_allow_html=True)
    if st.button("Open all lessons", key="discover_all_lessons"):
        st.session_state.page = "Lessons & Quizzes"
        st.rerun()
elif page == "Lessons & Quizzes":
    if not st.session_state.get("auth_user_id"):
        st.markdown('<div class="hero"><div class="eyebrow">PERSONALISED LEARNING</div><h1>Create your NOVA account</h1><p class="muted">Lessons, assessments and improvement plans are saved to your learner profile. Create an account or sign in to continue.</p></div>', unsafe_allow_html=True)
        if st.button("Create account / Sign in", type="primary", use_container_width=True, key="lesson_account_gate"):
            st.session_state.auth_screen = True
            st.rerun()
        st.stop()
    if not st.session_state.get("diagnostic_complete"):
        st.markdown('<div class="hero"><div class="eyebrow">STARTING-POINT CHECK REQUIRED</div><h1>Complete your diagnostic first</h1><p class="muted">NOVA needs your five-subject diagnostic results before it can personalise lessons, assessments and your improvement pathway.</p></div>', unsafe_allow_html=True)
        if st.button("Go to Learner Setup and diagnostic", type="primary", use_container_width=True, key="lesson_diagnostic_gate"):
            st.session_state.page = "Learner Setup"
            st.rerun()
        st.stop()
    heading("THE LEARNING LIBRARY", "Lessons & Quizzes", "Clear explanations, useful examples and short checks for understanding.")
    st.markdown(
        '<div style="display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap;padding:0 0 1.1rem;border-bottom:1px solid var(--nova-line);margin-bottom:1.5rem">'
        '<div><div class="eyebrow">YOUR LEARNING SPACE</div><div style="font-size:.92rem;color:var(--nova-muted)">Choose a topic and work through it at your own pace.</div></div>'
        '<div class="small-note">Guest progress is saved for this session · Sign in to sync across visits</div></div>',
        unsafe_allow_html=True
    )

    year_options = ["Choose year level"] + YEAR_LEVELS
    saved_year = st.session_state.get("learner_year", "")
    default_year_index = year_options.index(saved_year) if saved_year in year_options else 0
    year_col, subject_col = st.columns([1, 1])
    with year_col:
        selected_year = st.selectbox("YEAR LEVEL", year_options, index=default_year_index, key="lesson_year_level")
    with subject_col:
        subject_filter = st.selectbox("SUBJECT", ["All subjects"] + DIAGNOSTIC_SUBJECTS, key="lesson_subject_filter")

    if selected_year == "Choose year level":
        st.info("Choose your year level to see lessons written for that stage. You can also set it in Learner Setup.")
        st.stop()

    st.session_state.learner_year = selected_year
    lesson_names = [
        name for name, item in LESSONS.items()
        if item.get("year_level") == selected_year
        and (subject_filter == "All subjects" or item.get("subject") == subject_filter)
    ]
    published_for_year = sum(1 for item in LESSONS.values() if item.get("year_level") == selected_year)
    st.caption(f"{published_for_year} published lesson(s) for {selected_year} · Content is shown only at its assigned year level.")
    if not lesson_names:
        message = f"There are no published lessons for {selected_year}"
        if subject_filter != "All subjects":
            message += f" in {subject_filter}"
        st.info(message + ". This year level is part of NOVA's curriculum plan, but its lessons still need to be written and reviewed.")
        st.stop()
    preferred_lesson = st.session_state.get("selected_lesson")
    preferred_index = lesson_names.index(preferred_lesson) if preferred_lesson in lesson_names else 0
    lesson_name = st.selectbox("SELECT A LESSON", lesson_names, index=preferred_index, key="selected_lesson", label_visibility="visible")
    lesson = LESSONS[lesson_name]
    lesson_index = list(LESSONS).index(lesson_name)
    completed = lesson_name in st.session_state.completed_lessons

    left, right = st.columns([1.55, 1], gap="large")
    with left:
        st.markdown(
            f'<div class="panel" style="padding:1.65rem 1.7rem;margin-bottom:1.1rem">'
            f'<div class="eyebrow">{lesson["subject"].upper()} <span style="color:var(--nova-muted)">/</span> {lesson["level"].upper()}</div>'
            f'<h2 style="font-size:1.8rem;margin:.65rem 0 .45rem">{lesson_name}</h2>'
            f'<p class="muted" style="margin:0">A focused lesson designed to help you understand the essentials and apply what you learn.</p>'
            f'<div style="display:flex;gap:22px;flex-wrap:wrap;margin-top:1.25rem;padding-top:1rem;border-top:1px solid var(--nova-line)">'
            f'<div><div class="eyebrow">LESSON</div><b>{lesson_index + 1:02d} <span class="muted">/ {len(lesson_names):02d}</span></b></div>'
            f'<div><div class="eyebrow">LEARNING SECTIONS</div><b>{len(lesson["sections"])}</b></div>'
            f'<div><div class="eyebrow">KNOWLEDGE CHECK</div><b>{len(lesson["quiz"])} questions</b></div>'
            f'</div></div>',
            unsafe_allow_html=True
        )
        st.markdown('<div class="eyebrow">WHAT YOU WILL LEARN</div>', unsafe_allow_html=True)
        for goal in lesson["goals"]:
            st.markdown(
                f'<div style="display:flex;gap:12px;align-items:flex-start;padding:.55rem 0;border-bottom:1px solid var(--nova-line)">'
                f'<span style="color:var(--nova-cyan);font-weight:700">—</span><span>{goal}</span></div>',
                unsafe_allow_html=True
            )

    with right:
        status_label = "COMPLETED" if completed else "IN PROGRESS"
        status_tint = "var(--nova-cyan)" if completed else "var(--nova-violet)"
        st.markdown(
            f'<div class="panel" style="padding:1.4rem;height:auto">'
            f'<div class="eyebrow">YOUR STATUS</div>'
            f'<div style="font-size:1.2rem;font-weight:700;margin:.45rem 0;color:{status_tint}">{status_label}</div>'
            f'<p class="small-note" style="margin:.25rem 0 1rem">Finish the lesson and knowledge check to build your learning record.</p>'
            f'<div style="height:1px;background:var(--nova-line);margin:1rem 0"></div>'
            f'<div class="eyebrow">REWARD</div><div style="font-size:1.55rem;font-weight:800">+50 XP</div>'
            f'<div class="small-note">For marking this lesson complete</div></div>',
            unsafe_allow_html=True
        )
        st.write("")
        if completed:
            st.success("You have completed this lesson.")
        else:
            st.caption("Take your time. You can revisit any section whenever you need.")

    st.markdown("---")
    st.markdown('<div class="eyebrow">THE LESSON</div><h2>Build your understanding</h2><p class="muted">Work through each section in order. Open a section to read the explanation.</p>', unsafe_allow_html=True)
    for section_number, (section_title, section_text) in enumerate(lesson["sections"], 1):
        with st.expander(f"{section_number:02d}   {section_title}", expanded=(section_number == 1)):
            st.markdown(f'<div style="max-width:780px;line-height:1.85">{section_text}</div>', unsafe_allow_html=True)

    st.markdown(
        '<div class="panel" style="margin-top:1rem;padding:1.4rem 1.6rem">'
        '<div class="eyebrow">PUT IT INTO PRACTICE</div><h3 style="margin:.45rem 0 .6rem">Worked example</h3>'
        f'<p style="margin:0;line-height:1.8">{lesson["example"]}</p></div>',
        unsafe_allow_html=True
    )

    st.markdown("---")
    st.markdown('<div class="eyebrow">CHECK YOUR UNDERSTANDING</div><h2>Quick knowledge check</h2><p class="muted">Answer each question, then submit to see your score and explanations.</p>', unsafe_allow_html=True)
    quiz_key = lesson_name
    with st.form(f"lesson_quiz_{lesson_name}"):
        selected_answers = []
        for qi, question in enumerate(lesson["quiz"]):
            st.markdown(
                f'<div style="padding:.8rem 0 .25rem;border-top:1px solid var(--nova-line)">'
                f'<div class="eyebrow">QUESTION {qi + 1:02d} / {len(lesson["quiz"]):02d}</div>'
                f'<div style="font-size:1.02rem;font-weight:600;margin:.35rem 0 .65rem">{question["q"]}</div></div>',
                unsafe_allow_html=True
            )
            selected_answers.append(st.radio(
                f"Answer to question {qi + 1}",
                question["choices"],
                index=None,
                key=f"lesson_{lesson_name}_q{qi}",
                label_visibility="collapsed"
            ))
        submitted = st.form_submit_button("Submit answers", use_container_width=True)

    if submitted:
        if any(answer is None for answer in selected_answers):
            st.warning("Please answer every question before submitting.")
        else:
            correct_count = sum(answer == question["answer"] for answer, question in zip(selected_answers, lesson["quiz"]))
            missed_questions = [
                {"question": question["q"], "correct_answer": question["answer"],
                 "explanation": question.get("why", "Review the lesson and retry this skill.")}
                for answer, question in zip(selected_answers, lesson["quiz"])
                if answer != question["answer"]
            ]
            st.session_state.lesson_quiz_results[quiz_key] = {
                "score": correct_count, "answers": selected_answers,
                "missed_questions": missed_questions
            }
            st.session_state.quiz_history.append({"lesson": quiz_key, "score": correct_count, "total": len(lesson["quiz"]), "date": date.today().isoformat()})
            st.session_state.xp += 10 + correct_count * 5
            record_activity()
            st.session_state.study_plans[lesson_name] = {
                "subject": lesson["subject"], "score": correct_count,
                "total": len(lesson["quiz"]), "missed_questions": missed_questions,
                "updated": date.today().isoformat()
            }
            save_learner_progress()

    result = st.session_state.lesson_quiz_results.get(quiz_key)
    if result:
        st.markdown("### Your results")
        score_percent = round(result["score"] / len(lesson["quiz"]) * 100)
        st.markdown(
            f'<div class="panel" style="padding:1.25rem 1.5rem;margin-bottom:1rem">'
            f'<div class="eyebrow">QUIZ SCORE</div>'
            f'<div style="font-family:Manrope,sans-serif;font-size:2rem;font-weight:800">{result["score"]} <span class="muted" style="font-size:1.1rem">/ {len(lesson["quiz"])}</span></div>'
            f'<div class="small-note">{score_percent}% correct</div></div>',
            unsafe_allow_html=True
        )
        for qi, (answer, question) in enumerate(zip(result["answers"], lesson["quiz"]), 1):
            if answer == question["answer"]:
                st.success(f"Question {qi}: Correct")
            else:
                st.error(f"Question {qi}: Review this one — the correct answer is {question['answer']}.")
            st.write(question["why"])
        if result["score"] == len(lesson["quiz"]):
            st.success("Excellent work — every answer is correct.")

        plan = st.session_state.study_plans.get(lesson_name, {})
        st.markdown("---")
        st.markdown('<div class="eyebrow">YOUR PERSONAL IMPROVEMENT PATHWAY</div><h2>What to work on next</h2>', unsafe_allow_html=True)
        if not plan.get("missed_questions"):
            st.success("You answered every question correctly. Move to the extension tasks to deepen your understanding.")
            st.markdown("1. Explain the key idea from this lesson without notes.\n2. Create and solve your own example.\n3. Try a harder question in this subject.\n4. Revisit the quiz later to check long-term recall.")
        else:
            st.write(f"NOVA found **{len(plan['missed_questions'])} skill area(s)** to strengthen.")
            for task_number, missed in enumerate(plan["missed_questions"], 1):
                with st.expander(f"Focus area {task_number}: {missed['question']}", expanded=(task_number == 1)):
                    st.write("**Key idea to review**")
                    st.write(missed["explanation"])
                    st.write("**Your practice tasks**")
                    st.markdown("- Re-read the relevant lesson section and write a short summary.\n- Rework the example, explaining each step.\n- Create a new example and solve it without notes.\n- Complete 3 extra practice questions on this skill.\n- Retry the knowledge check and aim for full marks.")
            st.info("Mastery target: reach at least 90% on a fresh practice check before moving on. This is a learning goal, not an official grade.")
        st.caption("Your improvement pathway is saved to your NOVA account and updates after each lesson quiz.")

    st.markdown("---")
    if completed:
        st.success("Lesson completed — you can revisit it at any time.")
    elif st.button("Mark lesson as complete · Earn 50 XP", use_container_width=True):
        st.session_state.completed_lessons.append(lesson_name)
        st.session_state.xp += 50
        record_activity()
        st.rerun()
elif page == "My Learning":
    completed_count = len(st.session_state.completed_lessons)
    total_lessons = len(LESSONS)
    completion_rate = round((completed_count / total_lessons) * 100) if total_lessons else 0
    remaining_lessons = [name for name in LESSONS if name not in st.session_state.completed_lessons]
    recent_quizzes = list(reversed(st.session_state.quiz_history[-4:]))
    next_lesson = remaining_lessons[0] if remaining_lessons else None

    heading("YOUR WORKSPACE", "My Learning", "A clear view of what you have learned, what you are working on and where to go next.")

    st.markdown(
        '<div style="display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap;padding:0 0 1.15rem;border-bottom:1px solid var(--nova-line);margin-bottom:1.5rem">'
        '<div><div class="eyebrow">LEARNING OVERVIEW</div><div style="font-size:.92rem;color:var(--nova-muted)">Your progress, organised in one place.</div></div>'
        f'<div class="small-note">{"ACCOUNT SYNC ON" if st.session_state.get("auth_user_id") else "GUEST SESSION"}</div></div>',
        unsafe_allow_html=True
    )

    metric_cols = st.columns(3)
    metric_data = [
        (str(completed_count), "LESSONS COMPLETED"),
        (f"{completion_rate}%", "LIBRARY PROGRESS"),
        (str(len(st.session_state.quiz_history)), "QUIZZES SUBMITTED")
    ]
    for col, (value, label) in zip(metric_cols, metric_data):
        with col:
            st.markdown(
                f'<div style="padding:.35rem 0 1rem;border-bottom:1px solid var(--nova-line)">'
                f'<div class="eyebrow">{label}</div><div class="metric">{value}</div></div>',
                unsafe_allow_html=True
            )

    st.write("")
    main_col, side_col = st.columns([1.45, 1], gap="large")
    with main_col:
        st.markdown('<div class="eyebrow">PICK UP WHERE YOU LEFT OFF</div><h2>Your next lesson</h2>', unsafe_allow_html=True)
        if next_lesson:
            next_data = LESSONS[next_lesson]
            st.markdown(
                f'<div class="panel" style="padding:1.55rem;min-height:210px">'
                f'<div class="eyebrow">{next_data["subject"].upper()} · {next_data["level"].upper()}</div>'
                f'<h2 style="margin:.7rem 0 .45rem">{next_lesson}</h2>'
                f'<p class="muted">Continue building your understanding with a focused lesson, worked example and knowledge check.</p>'
                f'<div class="small-note">{len(next_data["sections"])} learning sections · {len(next_data["quiz"])} quiz questions</div>'
                f'</div>',
                unsafe_allow_html=True
            )
            if st.button("Open lesson library", key="my_learning_continue", use_container_width=True):
                st.session_state.page = "Lessons & Quizzes"
                st.rerun()
        else:
            st.markdown(
                '<div class="panel" style="padding:1.55rem;min-height:210px">'
                '<div class="eyebrow">LIBRARY COMPLETE</div><h2>You have reached every lesson.</h2>'
                '<p class="muted">Great work. Revisit a topic to strengthen your understanding or explore new content as it is added.</p></div>',
                unsafe_allow_html=True
            )
            if st.button("Revisit lessons", key="my_learning_revisit", use_container_width=True):
                st.session_state.page = "Lessons & Quizzes"
                st.rerun()

    with side_col:
        st.markdown('<div class="eyebrow">YOUR LEARNING PATH</div><h2>Library progress</h2>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="panel" style="padding:1.45rem">'
            f'<div style="display:flex;justify-content:space-between;align-items:baseline;gap:12px">'
            f'<span class="muted">Overall completion</span><b style="font-size:1.35rem">{completion_rate}%</b></div>'
            f'<div style="height:8px;background:#252c38;border-radius:20px;overflow:hidden;margin:1rem 0 .65rem">'
            f'<div style="height:100%;width:{completion_rate}%;background:linear-gradient(90deg,#8d7af0,#75dce5);border-radius:20px"></div></div>'
            f'<div class="small-note">{completed_count} of {total_lessons} lessons completed</div>'
            f'<div style="border-top:1px solid var(--nova-line);margin:1.1rem 0 .9rem"></div>'
            f'<div style="display:flex;justify-content:space-between"><span class="muted">Remaining</span><b>{max(total_lessons-completed_count,0)}</b></div>'
            f'</div>',
            unsafe_allow_html=True
        )

    st.markdown("---")
    left, right = st.columns([1.2, 1], gap="large")
    with left:
        st.markdown('<div class="eyebrow">COMPLETED WORK</div><h2>Your lessons</h2>', unsafe_allow_html=True)
        if st.session_state.completed_lessons:
            for index, lesson_title in enumerate(st.session_state.completed_lessons):
                subject = LESSONS.get(lesson_title, {}).get("subject", "Learning")
                st.markdown(
                    f'<div style="display:flex;justify-content:space-between;align-items:center;gap:12px;padding:.85rem .15rem;border-bottom:1px solid var(--nova-line)">'
                    f'<div><div style="font-weight:600">{lesson_title}</div><div class="small-note">{subject}</div></div>'
                    f'<div style="color:var(--nova-cyan);font-size:.76rem;font-weight:700;letter-spacing:.08em">COMPLETED</div></div>',
                    unsafe_allow_html=True
                )
        else:
            st.markdown(
                '<div class="panel" style="padding:1.25rem"><div class="eyebrow">READY WHEN YOU ARE</div>'
                '<h3>Start with one lesson.</h3><p class="muted">Your completed lessons will appear here, making it easy to track what you have covered.</p></div>',
                unsafe_allow_html=True
            )
            if st.button("Explore available lessons", key="my_learning_empty_cta"):
                st.session_state.page = "Lessons & Quizzes"
                st.rerun()

    with right:
        st.markdown('<div class="eyebrow">RECENT ACTIVITY</div><h2>Quiz history</h2>', unsafe_allow_html=True)
        if recent_quizzes:
            for item in recent_quizzes:
                percent = round((item["score"] / item["total"]) * 100) if item["total"] else 0
                st.markdown(
                    f'<div style="padding:.8rem 0;border-bottom:1px solid var(--nova-line)">'
                    f'<div style="font-weight:600">{item["lesson"]}</div>'
                    f'<div style="display:flex;justify-content:space-between;gap:10px;margin-top:.25rem">'
                    f'<span class="small-note">{item["date"]}</span><span style="font-weight:700;color:var(--nova-cyan)">{item["score"]}/{item["total"]} · {percent}%</span>'
                    f'</div></div>',
                    unsafe_allow_html=True
                )
        else:
            st.markdown(
                '<div class="panel" style="padding:1.25rem"><div class="eyebrow">NO QUIZZES YET</div>'
                '<p class="muted" style="margin:.5rem 0 0">Complete a lesson knowledge check and your results will show up here.</p></div>',
                unsafe_allow_html=True
            )

    st.markdown("---")
    if st.session_state.get("auth_user_id"):
        st.caption("Your learning progress is connected to your NOVA account and syncs through your account.")
    else:
        st.caption("Guest progress is kept for this app session. Sign in to keep your learning record across visits and devices.")
elif page == "AI Tutor":
    heading("LEARNING SUPPORT","AI Tutor","Ask a question and get a clear starting explanation.")
    st.caption("Starter version: uses built-in educational responses. It is not connected to a live AI model.")
    for msg in st.session_state.tutor_messages:
        with st.chat_message(msg["role"]): st.write(msg["content"])
    prompt = st.chat_input("Ask about a topic, concept or question...")
    if prompt:
        st.session_state.tutor_messages.append({"role":"user","content":prompt})
        reply = local_tutor_reply(prompt)
        st.session_state.tutor_messages.append({"role":"assistant","content":reply})
        st.rerun()
    if st.button("Clear conversation"):
        st.session_state.tutor_messages=[]; st.rerun()
elif page == "Exam Centre":
    heading("NOVA EXAM CENTRE","Practise with purpose","Choose an assessment and work through original practice questions.")
    st.warning("NOVA questions are unofficial practice material. They are not official exam papers and are not endorsed by any assessment provider.")
    if not st.session_state.exam_active:
        assessment = st.selectbox("Assessment",ASSESSMENTS,index=0)
        fmt = st.selectbox("Practice format",["Individual practice","Full mock exam (coming soon)"])
        difficulty = st.selectbox("Difficulty",["Beginner","Intermediate","Advanced"],index=1)
        st.selectbox("Region",["Australia","International"])
        st.markdown('<div class="small-note">Australia is the first region supported. More assessment-specific content will be added over time.</div>',unsafe_allow_html=True)
        if st.button("Start practice session",use_container_width=True):
            if fmt.startswith("Full mock"):
                st.info("Full timed mock exams are planned but are not available in this starter version. Choose Individual practice to begin.")
            else:
                st.session_state.assessment=assessment
                st.session_state.difficulty=difficulty
                st.session_state.exam_questions=QUESTIONS.get(assessment,QUESTIONS["JMSS"])
                st.session_state.exam_index=0
                st.session_state.exam_score=0
                st.session_state.exam_answers=[]
                st.session_state.exam_recorded=False
                st.session_state.exam_active=True
                st.rerun()
    else:
        questions=st.session_state.exam_questions
        idx=st.session_state.exam_index
        if idx < len(questions):
            q=questions[idx]
            st.progress(idx/len(questions),text=f"Question {idx+1} of {len(questions)} · {st.session_state.assessment}")
            st.markdown(f'<div class="eyebrow">{q["topic"]} · {st.session_state.difficulty}</div>',unsafe_allow_html=True)
            st.subheader(q["q"])
            answer=st.radio("Choose your answer",q["choices"],key=f"answer_{idx}",index=None)
            if st.button("Check answer",disabled=answer is None):
                correct=answer==q["answer"]
                if correct: st.session_state.exam_score+=1
                st.session_state.exam_answers.append({"correct":correct,"chosen":answer,"expected":q["answer"],"why":q["why"]})
                st.session_state.exam_index+=1
                st.rerun()
            if idx>0:
                previous=st.session_state.exam_answers[idx-1]
                st.markdown("---")
                st.success("Correct!" if previous["correct"] else f'Not quite. Correct answer: {previous["expected"]}')
                st.write(previous["why"])
        else:
            st.markdown('<div class="hero"><div class="eyebrow">SESSION COMPLETE</div><h2>Nice work. Every question is progress.</h2></div>',unsafe_allow_html=True)
            st.metric("Your score",f'{st.session_state.exam_score} / {len(questions)}')
            if not st.session_state.exam_recorded:
                st.session_state.exam_history.append({"assessment": st.session_state.assessment, "score": st.session_state.exam_score, "total": len(questions), "date": date.today().isoformat()})
                st.session_state.xp += st.session_state.exam_score * 10
                record_activity()
                st.session_state.exam_recorded = True
            for i,item in enumerate(st.session_state.exam_answers,1):
                st.markdown(f'**Question {i}:** {"Correct" if item["correct"] else "Review"}')
                if not item["correct"]: st.write(f'Correct answer: {item["expected"]}. {item["why"]}')
            if st.button("Finish and return to setup"):
                st.session_state.exam_active=False; st.rerun()
        if st.button("End session"):
            st.session_state.exam_active=False; st.rerun()
elif page == "Achievements":
    heading("MILESTONES","Achievements","Celebrate the learning milestones you reach.")
    achievements = [
        ("First lesson", len(st.session_state.completed_lessons) >= 1, "Complete one lesson"),
        ("Knowledge seeker", len(st.session_state.quiz_history) >= 3, "Submit three quizzes"),
        ("Practice makes progress", len(st.session_state.exam_history) >= 1, "Finish an exam practice session"),
        ("Century club", st.session_state.xp >= 100, "Earn 100 XP")
    ]
    for title, unlocked, description in achievements:
        if unlocked:
            st.success(f"🏆 **{title}** — {description}")
        else:
            st.markdown(f'<div class="panel" style="margin-bottom:10px"><b>🔒 {title}</b><div class="small-note">{description}</div></div>', unsafe_allow_html=True)
elif page == "Tournaments":
    heading("NOVA COMPETITIVE LEARNING", "Tournament Arena", "Short, timed knowledge challenges. Compete against your own best and build your skills.")
    st.markdown(
        '<div class="panel" style="padding:1.25rem 1.45rem;margin-bottom:1.2rem">'
        '<div class="eyebrow">SEASON 0 · SOLO QUALIFIERS</div>'
        '<div style="font-size:1.15rem;font-weight:700;margin:.35rem 0">Prove what you know.</div>'
        '<div class="muted">This first release is a solo tournament prototype. Live multiplayer brackets and verified global rankings are not enabled yet.</div>'
        '</div>', unsafe_allow_html=True
    )

    tournament_year = st.session_state.get("learner_year", "")
    if tournament_year not in YEAR_LEVELS:
        st.warning("Set your year level in Learner Setup before entering a tournament.")
        if st.button("Open Learner Setup", key="tournament_setup"):
            st.session_state.page = "Learner Setup"
            st.rerun()
    else:
        available_subjects = sorted({
            item.get("subject") for item in LESSONS.values()
            if item.get("year_level") == tournament_year and item.get("quiz")
        })
        tournament_options = ["Mixed subjects"] + available_subjects

        st.markdown("---")
        st.markdown("### 🏆 Tournament leaderboard")
        leaderboard_filter = st.selectbox(
            "YEAR-LEVEL DIVISION · EVENT",
            ["All events"] + tournament_options,
            key="tournament_leaderboard_filter"
        )
        if not supabase or not st.session_state.get("auth_user_id"):
            st.info("Sign in to view the shared NOVA leaderboard.")
        else:
            try:
                leaderboard_response = supabase.rpc(
                    "get_tournament_leaderboard",
                    {
                        "p_year_level": tournament_year,
                        "p_event_name": None if leaderboard_filter == "All events" else leaderboard_filter
                    }
                ).execute()
                leaderboard_data = leaderboard_response.data or []
                if leaderboard_data:
                    leaderboard_rows = []
                    for rank, entry in enumerate(leaderboard_data, start=1):
                        seconds = int(entry.get("elapsed_seconds", 0))
                        leaderboard_rows.append({
                            "Rank": rank,
                            "Learner": entry.get("display_name", "NOVA Learner"),
                            "Event": entry.get("event_name", "Mixed subjects"),
                            "Score": f'{entry.get("score", 0)}/{entry.get("total", 0)}',
                            "Time": f"{seconds // 60:02d}:{seconds % 60:02d}"
                        })
                    st.dataframe(leaderboard_rows, hide_index=True, use_container_width=True)
                    st.caption("Ranked by percentage score, then total correct answers, then fastest time. Display names only.")
                else:
                    st.info("No completed tournament results in this division yet. Be the first to post a score!")
            except Exception:
                st.warning("The shared leaderboard is not set up yet. Run the tournament SQL setup in your Supabase project.")

        if not available_subjects:
            st.info(f"There are no tournament questions published for {tournament_year} yet. New events will appear as the year-level lesson library grows.")
        else:
            if st.session_state.tournament_subject not in tournament_options:
                st.session_state.tournament_subject = "Mixed subjects"
            if not st.session_state.tournament_active:
                stat_cols = st.columns(3)
                personal_records = st.session_state.tournament_history
                best_record = max(
                    personal_records,
                    key=lambda r: (r.get("score", 0) / max(1, r.get("total", 1)), r.get("score", 0)),
                    default=None
                )
                best_score_text = (
                    f"{best_record.get('score', 0)}/{best_record.get('total', 0)}"
                    if best_record else "—"
                )
                stat_cols[0].metric("PERSONAL BEST", best_score_text)
                stat_cols[1].metric("ROUNDS PLAYED", len(personal_records))
                stat_cols[2].metric("CURRENT LEVEL", tournament_year)
                st.markdown("### Enter an event")
                selected_event = st.selectbox("EVENT", tournament_options, key="tournament_event_choice")
                st.markdown(
                    '<div class="panel" style="padding:1.1rem 1.3rem;margin:.6rem 0 1rem">'
                    '<div class="eyebrow">CHALLENGE FORMAT</div>'
                    '<b>20–30 questions · 1 minute per question</b>'
                    '<div class="small-note" style="margin-top:.35rem">A longer, year-level challenge. Each round draws a fresh set of questions from the published lesson bank. Your score is saved to your personal tournament record.</div>'
                    '</div>', unsafe_allow_html=True
                )
                if st.button("Enter tournament", type="primary", use_container_width=True, key="start_nova_tournament"):
                    pool = []
                    for lesson_title, lesson_data in LESSONS.items():
                        if lesson_data.get("year_level") != tournament_year:
                            continue
                        if selected_event != "Mixed subjects" and lesson_data.get("subject") != selected_event:
                            continue
                        for question in lesson_data.get("quiz", []):
                            pool.append({
                                "lesson": lesson_title,
                                "subject": lesson_data.get("subject", "General"),
                                "q": question["q"],
                                "choices": question["choices"],
                                "answer": question["answer"],
                                "why": question.get("why", "Review the lesson explanation and try again.")
                            })

                    # Add year-band diagnostic questions so mixed tournaments have
                    # a substantial question pool even while the lesson library grows.
                    diagnostic_bank = DIAGNOSTIC_QUESTIONS_BY_BAND.get(
                        diagnostic_band_for_year(tournament_year), {}
                    )
                    for subject, subject_questions in diagnostic_bank.items():
                        if selected_event != "Mixed subjects" and subject != selected_event:
                            continue
                        for question in subject_questions:
                            if any(item["q"] == question["q"] for item in pool):
                                continue
                            pool.append({
                                "lesson": f"{subject} · Advanced challenge",
                                "subject": subject,
                                "q": question["q"],
                                "choices": question["choices"],
                                "answer": question["answer"],
                                "why": diagnostic_explanation(subject, question)
                            })

                    if len(pool) < 20:
                        st.warning(
                            f"This event currently has {len(pool)} unique published questions. "
                            "A tournament needs at least 20. Choose Mixed subjects or add more "
                            "year-level lesson quizzes before entering this event."
                        )
                    else:
                        round_size = random.randint(20, min(30, len(pool)))
                        st.session_state.tournament_questions = random.sample(pool, round_size)
                        st.session_state.tournament_subject = selected_event
                        st.session_state.tournament_started_at = time.time()
                        st.session_state.tournament_attempt += 1
                        st.session_state.tournament_active = True
                        st.session_state.tournament_last_result = None
                        st.rerun()
            else:
                tournament_time_limit = len(st.session_state.tournament_questions) * 60
                st.markdown(
                    f'<div class="panel" style="padding:1rem 1.25rem;margin-bottom:1rem">'
                    f'<div class="eyebrow">CHALLENGE ROUND · {st.session_state.tournament_subject.upper()}</div>'
                    f'<div style="display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap">'
                    f'<b>{len(st.session_state.tournament_questions)} questions</b>'
                    f'<b>{len(st.session_state.tournament_questions)}-minute time limit</b>'
                    f'</div><div class="small-note" style="margin-top:.35rem">The clock starts when you enter. Aim for accuracy under pressure; the time limit scales with the number of questions.</div></div>',
                    unsafe_allow_html=True
                )
                with st.form(f"nova_tournament_round_{st.session_state.tournament_attempt}"):
                    tournament_answers = []
                    for qi, question in enumerate(st.session_state.tournament_questions):
                        st.markdown(f"**Question {qi+1} of {len(st.session_state.tournament_questions)}**")
                        st.write(question["q"])
                        tournament_answers.append(st.radio(
                            f"Tournament answer {qi+1}", question["choices"],
                            index=None,
                            key=f"tournament_{st.session_state.tournament_attempt}_q{qi}",
                            label_visibility="collapsed"
                        ))
                    submitted_round = st.form_submit_button("Submit tournament round", use_container_width=True)
                if submitted_round:
                    if any(answer is None for answer in tournament_answers):
                        st.warning("Answer every question before submitting your round.")
                    else:
                        correct = sum(
                            answer == question["answer"]
                            for answer, question in zip(tournament_answers, st.session_state.tournament_questions)
                        )
                        duration = max(0, int(time.time() - st.session_state.tournament_started_at))
                        result_record = {
                            "year": tournament_year,
                            "event": st.session_state.tournament_subject,
                            "score": correct,
                            "total": len(st.session_state.tournament_questions),
                            "seconds": duration,
                            "time_limit_seconds": len(st.session_state.tournament_questions) * 60,
                            "date": date.today().isoformat()
                        }
                        result_record["xp_awarded"] = 200
                        st.session_state.tournament_history.append(result_record)
                        if supabase and st.session_state.get("auth_user_id"):
                            display_name = str(st.session_state.get("profile_name", "NOVA Learner")).strip()[:24]
                            if not display_name or "@" in display_name:
                                display_name = "NOVA Learner"
                            try:
                                supabase.table("tournament_leaderboard").insert({
                                    "user_id": st.session_state.auth_user_id,
                                    "display_name": display_name,
                                    "year_level": tournament_year,
                                    "event_name": st.session_state.tournament_subject,
                                    "score": correct,
                                    "total": len(st.session_state.tournament_questions),
                                    "elapsed_seconds": duration
                                }).execute()
                            except Exception:
                                st.warning("Your tournament result was saved locally, but it could not be posted to the shared leaderboard.")
                        st.session_state.xp += 200
                        record_activity()
                        st.session_state.tournament_last_result = {
                            "record": result_record,
                            "answers": tournament_answers,
                            "questions": st.session_state.tournament_questions
                        }
                        st.session_state.tournament_active = False
                        st.session_state.tournament_questions = []
                        save_learner_progress()
                        st.rerun()

            if st.session_state.tournament_last_result and not st.session_state.tournament_active:
                result = st.session_state.tournament_last_result
                record = result["record"]
                st.markdown("---")
                st.markdown("### Round result")
                result_cols = st.columns(3)
                result_cols[0].metric("SCORE", f'{record["score"]}/{record["total"]}')
                result_cols[1].metric("TIME", f'{record["seconds"]//60:02d}:{record["seconds"]%60:02d}')
                time_limit_seconds = record.get("time_limit_seconds", record.get("total", 20) * 60)
                result_cols[2].metric("RESULT", "On time" if record["seconds"] <= time_limit_seconds else "Over time")
                st.success("Tournament completed — +200 XP awarded!")
                if record["seconds"] <= time_limit_seconds:
                    st.success("Round completed within the time limit.")
                else:
                    st.warning("Your answers were recorded, but this round exceeded the time limit.")
                with st.expander("Review answers and explanations"):
                    for qi, question in enumerate(result["questions"]):
                        chosen = result["answers"][qi]
                        correct_answer = question["answer"]
                        st.markdown(f"**{qi+1}. {question['q']}**")
                        st.write(f"Your answer: {chosen}")
                        st.write(f"Correct answer: {correct_answer}")
                        st.caption(question["why"])
                if st.button("Play another round", key="tournament_play_again"):
                    st.session_state.tournament_last_result = None
                    st.rerun()

    if st.session_state.tournament_history:
        st.markdown("---")
        st.markdown("### Your recent tournament results")
        for record in reversed(st.session_state.tournament_history[-5:]):
            st.markdown(
                f'<div style="display:flex;justify-content:space-between;gap:12px;padding:.7rem 0;border-bottom:1px solid var(--nova-line)">'
                f'<span><b>{record.get("event","Mixed subjects")}</b><br><span class="small-note">{record.get("year","")} · {record.get("date","")}</span></span>'
                f'<b>{record.get("score",0)}/{record.get("total",5)}</b></div>', unsafe_allow_html=True
            )
elif page == "My Progress":
    xp_total = int(st.session_state.xp)
    rank = rank_details(xp_total)
    rank_progress = rank["progress"]
    xp_to_next = max(0, rank["next_xp"] - xp_total) if rank["next_xp"] is not None else 0
    streak_days = current_streak()
    completed_count = len(st.session_state.completed_lessons)
    quiz_records = st.session_state.quiz_history
    exam_records = st.session_state.exam_history
    all_assessments = quiz_records + exam_records
    scored_records = [item for item in all_assessments if item.get("total", 0)]
    total_correct = sum(item.get("score", 0) for item in scored_records)
    total_questions = sum(item.get("total", 0) for item in scored_records)
    overall_accuracy = round((total_correct / total_questions) * 100) if total_questions else 0

    heading("YOUR DEVELOPMENT", "My Progress", "Understand your momentum, celebrate your milestones and see what to focus on next.")

    st.markdown(
        '<div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;padding-bottom:1rem;border-bottom:1px solid var(--nova-line);margin-bottom:1.35rem">'
        '<div><div class="eyebrow">LEARNER OVERVIEW</div><div class="muted">Your progress at a glance</div></div>'
        f'<div class="small-note">{"ACCOUNT SYNC ON" if st.session_state.get("auth_user_id") else "GUEST SESSION"}</div></div>',
        unsafe_allow_html=True
    )

    top = st.columns(4)
    for col, value, label in [
        (top[0], f"{xp_total:,}", "TOTAL XP"),
        (top[1], rank["name"], "CURRENT RANK"),
        (top[2], str(streak_days), "DAY STREAK"),
        (top[3], f"{overall_accuracy}%" if total_questions else "—", "QUIZ ACCURACY")
    ]:
        with col:
            st.markdown(
                f'<div style="padding:.65rem 0 1rem;border-bottom:1px solid var(--nova-line)">'
                f'<div class="eyebrow">{label}</div><div class="metric">{value}</div></div>',
                unsafe_allow_html=True
            )

    st.write("")
    progress_col, activity_col = st.columns([1.05, 1.35], gap="large")
    with progress_col:
        st.markdown('<div class="eyebrow">RANK PROGRESSION</div><h2>Your next milestone</h2>', unsafe_allow_html=True)
        next_rank_line = (
            f'{xp_to_next:,} XP to {rank["next_name"]}'
            if rank["next_name"] else "You have reached the highest NOVA rank."
        )
        st.markdown(
            f'<div class="panel" style="padding:1.45rem">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;gap:12px">'
            f'<div><div class="small-note">CURRENT RANK</div><div style="font-size:2rem;font-weight:750">{rank["name"]}</div></div>'
            f'<div style="font-size:1.8rem;color:var(--nova-violet)">✦</div></div>'
            f'<div style="height:9px;background:#252c38;border-radius:20px;overflow:hidden;margin:1.1rem 0 .65rem">'
            f'<div style="height:100%;width:{rank_progress:.2f}%;background:linear-gradient(90deg,#8d7af0,#75dce5);border-radius:20px"></div></div>'
            f'<div style="display:flex;justify-content:space-between;gap:10px"><span class="small-note">{xp_total:,} XP</span><span class="small-note">{next_rank_line}</span></div>'
            f'</div>',
            unsafe_allow_html=True
        )
        st.caption("Earn XP through lessons, quizzes, exams and tournament rounds to climb the NOVA ranks.")

    with activity_col:
        st.markdown('<div class="eyebrow">CONSISTENCY</div><h2>Last 7 days</h2>', unsafe_allow_html=True)
        active_days = set(st.session_state.activity_dates)
        today = date.today()
        week_days = [today - timedelta(days=offset) for offset in range(6, -1, -1)]
        day_labels = ["M", "T", "W", "T", "F", "S", "S"]
        bars = []
        for day in week_days:
            active = day.isoformat() in active_days
            height = "42px" if active else "12px"
            fill = "linear-gradient(180deg,#9a86ff,#75dce5)" if active else "#303744"
            bars.append(
                f'<div style="display:flex;flex-direction:column;align-items:center;justify-content:flex-end;gap:.55rem;flex:1;min-width:0">'
                f'<div style="height:52px;display:flex;align-items:flex-end"><div style="height:{height};width:20px;max-width:100%;border-radius:6px;background:{fill}"></div></div>'
                f'<span class="small-note">{day_labels[day.weekday()]}</span></div>'
            )
        active_count = sum(1 for day in week_days if day.isoformat() in active_days)
        st.markdown(
            f'<div class="panel" style="padding:1.35rem">'
            f'<div style="display:flex;justify-content:space-between;align-items:baseline;gap:10px;margin-bottom:1rem">'
            f'<span class="muted">Days active this week</span><b style="font-size:1.35rem">{active_count}/7</b></div>'
            f'<div style="display:flex;align-items:flex-end;justify-content:space-around;gap:8px">{ "".join(bars) }</div>'
            f'</div>',
            unsafe_allow_html=True
        )

    st.markdown("---")
    st.markdown('<div class="eyebrow">LEARNING ACHIEVEMENTS</div><h2>What you have accomplished</h2>', unsafe_allow_html=True)
    achievement_cols = st.columns(3)
    milestones = [
        ("First steps", "Complete your first lesson", completed_count >= 1),
        ("Knowledge builder", "Complete 5 lessons", completed_count >= 5),
        ("Quiz explorer", "Submit 3 quizzes", len(quiz_records) >= 3)
    ]
    for col, (title, description, achieved) in zip(achievement_cols, milestones):
        with col:
            label = "UNLOCKED" if achieved else "IN PROGRESS"
            color = "var(--nova-cyan)" if achieved else "var(--nova-muted)"
            st.markdown(
                f'<div class="panel" style="padding:1.1rem;min-height:132px">'
                f'<div style="font-size:.68rem;letter-spacing:.12em;font-weight:700;color:{color}">{label}</div>'
                f'<div style="font-weight:700;margin:.55rem 0 .25rem">{title}</div>'
                f'<div class="small-note">{description}</div></div>',
                unsafe_allow_html=True
            )

    st.markdown("---")
    history_col, focus_col = st.columns([1.25, 1], gap="large")
    with history_col:
        st.markdown('<div class="eyebrow">ASSESSMENT RECORD</div><h2>Recent results</h2>', unsafe_allow_html=True)
        recent_records = []
        for item in quiz_records[-4:]:
            recent_records.append(("QUIZ", item))
        for item in exam_records[-4:]:
            recent_records.append(("EXAM", item))
        recent_records = list(reversed(recent_records))[:6]
        if recent_records:
            for kind, item in recent_records:
                total = item.get("total", 0)
                score = item.get("score", 0)
                percent = round((score / total) * 100) if total else 0
                st.markdown(
                    f'<div style="display:flex;justify-content:space-between;align-items:center;gap:12px;padding:.8rem .1rem;border-bottom:1px solid var(--nova-line)">'
                    f'<div><div class="small-note">{kind} · {item.get("date", "")}</div><div style="font-weight:600">{item.get("lesson", item.get("assessment", "Practice session"))}</div></div>'
                    f'<div style="text-align:right;white-space:nowrap"><b>{score}/{total}</b><div class="small-note">{percent}%</div></div></div>',
                    unsafe_allow_html=True
                )
        else:
            st.markdown('<div class="panel" style="padding:1.2rem"><p class="muted">Your quiz and exam results will appear here when you complete a practice session.</p></div>', unsafe_allow_html=True)

    with focus_col:
        st.markdown('<div class="eyebrow">KEEP MOVING FORWARD</div><h2>Your learning focus</h2>', unsafe_allow_html=True)
        if completed_count < len(LESSONS):
            focus_text = "Keep building your foundation by completing another lesson."
            focus_action = "Go to lessons"
            focus_page = "Lessons & Quizzes"
        elif not quiz_records:
            focus_text = "Try a knowledge check to put your learning into practice."
            focus_action = "Explore lessons"
            focus_page = "Lessons & Quizzes"
        else:
            focus_text = "Revisit a topic, practise a new skill or try an assessment."
            focus_action = "Explore NOVA"
            focus_page = "Discover"
        st.markdown(
            f'<div class="panel" style="padding:1.25rem"><div class="eyebrow">SUGGESTED NEXT STEP</div>'
            f'<p class="muted" style="margin:.6rem 0 1rem">{focus_text}</p></div>',
            unsafe_allow_html=True
        )
        if st.button(focus_action, key="progress_next_step", use_container_width=True):
            st.session_state.page = focus_page
            st.rerun()

    if st.session_state.get("auth_user_id"):
        st.caption("Your progress is linked to your NOVA account and syncs through your account.")
    else:
        st.caption("Guest progress lasts for this app session. Sign in to save your learning record across visits and devices.")

st.markdown("---")
save_learner_progress()
st.markdown('<div class="small-note">NOVA · Learn without limits · Built for curious minds</div>',unsafe_allow_html=True)