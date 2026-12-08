import streamlit as st
from supabase import create_client
import random
from datetime import date, timedelta

st.set_page_config(page_title="NOVA | Learn without limits", page_icon="nova-icon.svg", layout="wide")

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

# Original starter questions. These establish a baseline; future question banks will be
# calibrated to the learner's selected year level and curriculum.
DIAGNOSTIC_QUESTIONS = {
    "Mathematics": [
        {"topic": "Number", "q": "What is 8 × 7?", "choices": ["48", "54", "56", "64"], "answer": "56"},
        {"topic": "Fractions", "q": "Which fraction is equal to one half?", "choices": ["1/3", "2/4", "2/5", "3/4"], "answer": "2/4"},
        {"topic": "Patterns and algebra", "q": "If n + 5 = 12, what is n?", "choices": ["5", "6", "7", "8"], "answer": "7"}
    ],
    "Science": [
        {"topic": "Biology", "q": "Which part of a plant mainly absorbs water from the soil?", "choices": ["Flower", "Roots", "Leaves", "Fruit"], "answer": "Roots"},
        {"topic": "Physical science", "q": "What force pulls objects towards Earth?", "choices": ["Friction", "Magnetism", "Gravity", "Electricity"], "answer": "Gravity"},
        {"topic": "Scientific investigation", "q": "In a fair test, why should other conditions be kept the same?", "choices": ["To make the test longer", "To isolate the effect of the changed variable", "To guarantee a preferred result", "To avoid recording results"], "answer": "To isolate the effect of the changed variable"}
    ],
    "English": [
        {"topic": "Reading comprehension", "q": "A character quietly closes the door and checks the empty hallway. What might this suggest?", "choices": ["They want to avoid being noticed", "They are leading a parade", "They are teaching a class", "They are outdoors"], "answer": "They want to avoid being noticed"},
        {"topic": "Grammar", "q": "Which sentence uses the correct subject–verb agreement?", "choices": ["The students walks home.", "The student walk home.", "The students walk home.", "The students walking home."], "answer": "The students walk home."},
        {"topic": "Writing", "q": "What is the main purpose of a topic sentence?", "choices": ["Introduce the paragraph's main idea", "List every reference", "Replace the conclusion", "Add an unrelated detail"], "answer": "Introduce the paragraph's main idea"}
    ],
    "Reasoning": [
        {"topic": "Patterns", "q": "What number comes next: 3, 6, 9, 12, ...?", "choices": ["13", "14", "15", "18"], "answer": "15"},
        {"topic": "Logic", "q": "All wugs are mammals. Which statement must be true?", "choices": ["All mammals are wugs", "Every wug is a mammal", "No wugs are mammals", "All wugs can fly"], "answer": "Every wug is a mammal"},
        {"topic": "Problem solving", "q": "A plan has 4 steps. Each step takes 5 minutes. How long will the plan take?", "choices": ["9 minutes", "15 minutes", "20 minutes", "25 minutes"], "answer": "20 minutes"}
    ],
    "Digital Technology": [
        {"topic": "Digital systems", "q": "Which component is commonly used to store files when a computer is turned off?", "choices": ["Monitor", "Storage drive", "Keyboard", "Speaker"], "answer": "Storage drive"},
        {"topic": "Computational thinking", "q": "What is an algorithm?", "choices": ["A type of screen", "A step-by-step set of instructions", "A computer brand", "A password only"], "answer": "A step-by-step set of instructions"},
        {"topic": "Digital safety", "q": "Which is the safest response to an unexpected message asking for your password?", "choices": ["Send it quickly", "Share it with friends", "Do not share it and check with a trusted adult or official support", "Post it publicly"], "answer": "Do not share it and check with a trusted adult or official support"}
    ]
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
if "profile_name" not in st.session_state: st.session_state.profile_name = "Learner"
if "exam_recorded" not in st.session_state: st.session_state.exam_recorded = False
if "auth_screen" not in st.session_state: st.session_state.auth_screen = False
if "learner_year" not in st.session_state: st.session_state.learner_year = ""
if "learner_age_range" not in st.session_state: st.session_state.learner_age_range = ""
if "learner_region" not in st.session_state: st.session_state.learner_region = "Australia"
if "diagnostic_results" not in st.session_state: st.session_state.diagnostic_results = {}
if "diagnostic_complete" not in st.session_state: st.session_state.diagnostic_complete = False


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

def set_auth_session(auth_response):
    session = getattr(auth_response, "session", None)
    user = getattr(auth_response, "user", None)
    if session and user:
        st.session_state.auth_access_token = session.access_token
        st.session_state.auth_refresh_token = session.refresh_token
        st.session_state.auth_user_id = user.id
        st.session_state.auth_email = user.email
        st.session_state.auth_screen = False
        return True
    return False

# Restore the signed-in Supabase session for this Streamlit browser session.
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
    if st.session_state.get("auth_user_id"):
        st.caption(st.session_state.get("auth_email", "Signed in"))
        if st.button("Log out", use_container_width=True):
            try:
                if supabase:
                    supabase.auth.sign_out()
            except Exception:
                pass
            for key in ["auth_access_token", "auth_refresh_token", "auth_user_id", "auth_email", "progress_loaded_user"]:
                st.session_state[key] = None
            st.rerun()
    else:
        st.caption("Guest mode · progress stays in this session")
        if st.button("Sign in / Create account", use_container_width=True):
            st.session_state.auth_screen = True
            st.rerun()
    st.caption(f"⭐ {st.session_state.xp} XP · Level {learner_level(st.session_state.xp)}")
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
            st.session_state.learner_year = selected_year
            st.session_state.learner_age_range = "" if selected_age == "Choose an age range" else selected_age
            st.session_state.learner_region = region
            save_learner_progress()
            st.success(f"Profile saved for {selected_year}. Next, complete the five-subject diagnostic.")
            st.rerun()

    if st.session_state.learner_year:
        st.markdown("---")
        heading("STARTING-POINT CHECK", "Five-subject diagnostic", "Answer these short questions without looking anything up. This is a starting snapshot, not a graded exam.")
        st.caption(f"Selected level: {st.session_state.learner_year} · {st.session_state.learner_region} curriculum context")
        if not st.session_state.diagnostic_complete:
            with st.form("nova_five_subject_diagnostic"):
                responses = {}
                for subject in DIAGNOSTIC_SUBJECTS:
                    st.markdown(f"### {subject}")
                    for q_index, question in enumerate(DIAGNOSTIC_QUESTIONS[subject]):
                        key = f"diag_{subject}_{q_index}"
                        responses[(subject, q_index)] = st.radio(
                            f"{q_index + 1}. {question['q']}",
                            question["choices"],
                            index=None,
                            key=key
                        )
                submitted = st.form_submit_button("Submit diagnostic", use_container_width=True)
            if submitted:
                unanswered = [subject for subject in DIAGNOSTIC_SUBJECTS for i in range(len(DIAGNOSTIC_QUESTIONS[subject])) if responses[(subject, i)] is None]
                if unanswered:
                    st.error("Please answer every question before submitting.")
                else:
                    results = {}
                    for subject in DIAGNOSTIC_SUBJECTS:
                        subject_answers = []
                        for i, question in enumerate(DIAGNOSTIC_QUESTIONS[subject]):
                            chosen = responses[(subject, i)]
                            subject_answers.append({
                                "topic": question["topic"],
                                "correct": chosen == question["answer"],
                                "chosen": chosen,
                                "answer": question["answer"]
                            })
                        score = sum(1 for item in subject_answers if item["correct"])
                        results[subject] = {
                            "score": score,
                            "total": len(subject_answers),
                            "accuracy": round(score / len(subject_answers) * 100),
                            "topics": subject_answers
                        }
                    st.session_state.diagnostic_results = results
                    st.session_state.diagnostic_complete = True
                    record_activity()
                    save_learner_progress()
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
                    st.write("**Topics to build on:** " + (", ".join(strengths) if strengths else "Keep practising the fundamentals in this subject."))
                    st.write("**Suggested focus:** " + (", ".join(focus) if focus else "Try more challenging questions to confirm your level."))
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
                    else:
                        st.caption("No priority gaps found in this short check. Try a more advanced follow-up assessment to confirm your level.")
            st.info("This short starter diagnostic is an initial guide, not a formal grade or a definitive measure of ability. NOVA will make it more precise with year-level question banks and follow-up checks.")
            if st.button("Retake diagnostic", use_container_width=False):
                st.session_state.diagnostic_complete = False
                st.session_state.diagnostic_results = {}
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
    m1, m2, m3 = st.columns(3)
    for col, number, label in [
        (m1, str(st.session_state.xp), "TOTAL XP"),
        (m2, str(len(st.session_state.completed_lessons)), "LESSONS COMPLETED"),
        (m3, str(current_streak()), "DAY STREAK"),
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
    heading("THE LEARNING LIBRARY", "Lessons & Quizzes", "Clear explanations, useful examples and short checks for understanding.")
    st.markdown(
        '<div style="display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap;padding:0 0 1.1rem;border-bottom:1px solid var(--nova-line);margin-bottom:1.5rem">'
        '<div><div class="eyebrow">YOUR LEARNING SPACE</div><div style="font-size:.92rem;color:var(--nova-muted)">Choose a topic and work through it at your own pace.</div></div>'
        '<div class="small-note">Guest progress is saved for this session · Sign in to sync across visits</div></div>',
        unsafe_allow_html=True
    )

    subject_filter = st.selectbox("FILTER BY SUBJECT", ["All subjects"] + DIAGNOSTIC_SUBJECTS, key="lesson_subject_filter")
    lesson_names = [name for name, item in LESSONS.items() if subject_filter == "All subjects" or item.get("subject") == subject_filter]
    if not lesson_names:
        st.info("There are no published lessons in this subject yet. The curriculum pathway is planned and content will be added in reviewed batches.")
        st.stop()
    preferred_lesson = st.session_state.get("selected_lesson")
    preferred_index = lesson_names.index(preferred_lesson) if preferred_lesson in lesson_names else 0
    lesson_name = st.selectbox("SELECT A LESSON", lesson_names, index=preferred_index, key="selected_lesson", label_visibility="visible")
    lesson = LESSONS[lesson_name]
    lesson_index = lesson_names.index(lesson_name)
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
    with st.form(f"lesson_quiz_{lesson_index}"):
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
                key=f"lesson_{lesson_index}_q{qi}",
                label_visibility="collapsed"
            ))
        submitted = st.form_submit_button("Submit answers", use_container_width=True)

    if submitted:
        if any(answer is None for answer in selected_answers):
            st.warning("Please answer every question before submitting.")
        else:
            correct_count = sum(answer == question["answer"] for answer, question in zip(selected_answers, lesson["quiz"]))
            st.session_state.lesson_quiz_results[quiz_key] = {"score": correct_count, "answers": selected_answers}
            st.session_state.quiz_history.append({"lesson": quiz_key, "score": correct_count, "total": len(lesson["quiz"]), "date": date.today().isoformat()})
            st.session_state.xp += 10 + correct_count * 5
            record_activity()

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
    heading("COMING SOON","Tournaments","Friendly learning competitions are being developed.")
    st.info("NOVA Tournaments are in progress. This area will open when the tournament experience is ready.")
elif page == "My Progress":
    xp_total = int(st.session_state.xp)
    level_number = learner_level(xp_total)
    xp_into_level = xp_total % 100
    xp_to_next = 100 - xp_into_level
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
        (top[1], str(level_number), "CURRENT LEVEL"),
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
        st.markdown('<div class="eyebrow">LEVEL PROGRESSION</div><h2>Your next milestone</h2>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="panel" style="padding:1.45rem">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;gap:12px">'
            f'<div><div class="small-note">CURRENT LEVEL</div><div style="font-size:2rem;font-weight:750">Level {level_number}</div></div>'
            f'<div style="font-size:1.8rem;color:var(--nova-violet)">✦</div></div>'
            f'<div style="height:9px;background:#252c38;border-radius:20px;overflow:hidden;margin:1.1rem 0 .65rem">'
            f'<div style="height:100%;width:{xp_into_level}%;background:linear-gradient(90deg,#8d7af0,#75dce5);border-radius:20px"></div></div>'
            f'<div style="display:flex;justify-content:space-between;gap:10px"><span class="small-note">{xp_into_level} / 100 XP</span><span class="small-note">{xp_to_next} XP to Level {level_number+1}</span></div>'
            f'</div>',
            unsafe_allow_html=True
        )
        st.caption("Every 100 XP advances your NOVA level.")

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