# NOVA Curriculum Programme

## Target

NOVA's long-term curriculum target is **13,000 original lessons**:

- Year levels: Prep, Years 1–12 (13 levels)
- Learning areas: Mathematics, Science, English, Reasoning, Digital Technology
- Lessons per learning area per year level: 200
- Lessons per year level: 1,000
- Total: 13 × 5 × 200 = 13,000

This is a production target, not a claim that all lessons already exist.

## Curriculum architecture

Organise content by year level, learning area, and module. Publish one JSON file per 20-lesson module so each batch can be reviewed and released independently.

Recommended content layout:

```text
curriculum/
  README.md
  schema.json
  prep/
    mathematics/
      module_01.json
      ...
      module_10.json
    science/
      ...
  year_1/
    ...
  ...
  year_12/
    ...
```

There are 65 year-level/learning-area tracks and 10 modules per track: **650 module files**, each containing 20 lessons. Each completed track therefore contains 200 lessons. The loader combines these files into the existing `LESSONS` interface so lesson browsing, completion tracking, XP, and dashboards continue to work.

## Lesson structure

Every published lesson should include:

- A stable, unique lesson ID
- A distinct title, year level, learning area, module, and sequence number
- Clear learning intentions and success criteria
- Prerequisite knowledge where relevant
- At least three teaching sections with explanations
- A worked example, investigation, text analysis, or practical application appropriate to the subject
- At least five original quiz questions, with answer choices, correct answers, and explanations
- An extension or challenge task
- Links to prerequisite and follow-on lessons where appropriate

Keep lesson fields compatible with the current app's lesson renderer: `subject`, `level`, `year_level`, `goals`, `sections`, `example`, and `quiz`. New fields can be added without removing these until the renderer is updated.

## Learning areas

1. **Mathematics** — number, algebra, measurement, geometry, statistics, probability, and mathematical reasoning, with increasingly advanced pathways in Years 11–12.
2. **Science** — biological, chemical, physical, Earth and space sciences, plus scientific inquiry and evidence.
3. **English** — reading, comprehension, vocabulary, grammar, writing, speaking, listening, and analysis of texts.
4. **Reasoning** — verbal, numerical, abstract, logical, spatial, and critical reasoning, with age-appropriate challenge.
5. **Digital Technology** — digital systems, data, algorithms, computational thinking, programming concepts, networks, cybersecurity awareness, and responsible technology use.

## Module planning

Each year-level/learning-area track is divided into **10 modules of 20 lessons**. Module names and exact content must be designed for that year level; do not reuse one generic module list across all years.

For each track:
- Module 1: lessons 1–20
- Module 2: lessons 21–40
- ...
- Module 10: lessons 181–200

Each module JSON file contains the track's `year_level`, `subject`, and exactly 20 lesson records. Lesson sequence numbers are 1–20 within that module; lesson IDs remain unique across the entire track.

## Quality and release rules

1. Write original explanations, examples, and questions. Do not copy textbook or exam-preparation materials.
2. Progress concepts from foundational understanding to application, reasoning, and transfer.
3. Make the content genuinely age-appropriate. Prep lessons should use simple language and concrete examples; Years 11–12 should have appropriately advanced concepts and depth.
4. Avoid superficial duplication. Changing names, numbers, or year labels does not make a new lesson.
5. Every quiz answer must exactly match one of its four choices and be checked against its explanation. Distractors should be plausible but unambiguous.
6. Validate IDs, required fields, 20-lesson module count, question counts, year levels, and duplicate titles before publishing a batch.
7. Release in reviewed batches. A track is not complete until all 10 modules (200 lessons) are present and validated.
8. Keep the diagnostic and placement system separate from lesson completion: diagnostic results should guide recommended starting points, not silently mark lessons complete.

## Build sequence

1. Establish the external curriculum data format and loader.
2. Preserve existing published lessons.
3. Build and validate one complete 20-lesson module as the quality benchmark.
4. Review the benchmark in the NOVA interface.
5. Expand module-by-module across year levels and learning areas.
6. Add curriculum coverage/progress reporting so incomplete tracks are clearly labelled.

## Compatibility requirement

The current app uses a `LESSONS` dictionary keyed by lesson title. During migration, keep that interface available to avoid breaking existing lesson browsing and progress features. Before introducing duplicate titles, update progress storage to use stable lesson IDs and provide a compatibility path for existing saved completions.
