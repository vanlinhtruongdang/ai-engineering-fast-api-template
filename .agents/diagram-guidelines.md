# Diagram guidelines

Read this guide before creating, changing, or reviewing a diagram, diagram
asset, or documentation page that relies on one.

## Diagrams and specifications

A diagram that illustrates a design document explains its owning specification; it does not define fields, cardinalities or rules. Implementation reads the specification, and uses the diagram to understand relationships and flows. If a diagram disagrees with its specification, report it and fix the diagram, guide and previews together. Do not encode the diagram's version in code. When a specification change alters what a diagram shows, update that diagram in the same change ([evidence and scope](evidence-and-scope.md#current-behavior-and-target-design)).

## Deliverable contract

- Project diagrams, guides and previews belong under `docs/diagrams/`. Keep
  any notices required by embedded icons with those deliverables; see the
  library's [third-party notices](../assets/diagrams/THIRD_PARTY_NOTICES.md).
- Create a diagram only when it answers a design, operational, or algorithmic
  question that prose does not make easy to inspect. Do not use one as
  decoration or to repeat a short list.
- Group diagram sets by topic in `docs/diagrams/<topic>/` (add a
  `<project>/` level when one repository documents several systems). Keep `<diagram>.drawio` and the reading
  guide `<diagram>.md` at the topic root; put screenshots in
  `previews/<diagram>.drawio.png`. All three artifacts are required and must
  be stored in the repository. An SVG export may supplement the screenshot
  in `previews/`.
- Maintain a `README.md` in `docs/diagrams/` (or each project directory) that
  links to its topic guides, editable sources, and previews. Add new topics as
  sibling directories rather than mixing unrelated diagram sets.
- Use [`assets/diagrams/component-library.drawio`](../assets/diagrams/component-library.drawio)
  as the first source of reusable components. It is self-contained: copied
  components do not depend on a local image path.
- Import individual SVGs from `assets/diagrams/icons/` only when a library
  component does not fit. Preserve the source notice and do not edit a
  third-party SVG merely to recolor or rebrand it.
- Search `assets/diagrams/catalog.json` by title or category to find a local
  SVG and its source. The palette separates AI, backend, database, network,
  platform, and observability components into pages; Fluent regular and color
  variants have separate pages. Keep one icon style within a diagram.

## Required reading guide and screenshots

Every diagram must have a corresponding reader-facing guide that explains
its meaning and goal. The guide must include:

1. The intended reader, the question the diagram answers, and the scope it
   covers. State what the reader should understand after reading it.
2. The screenshot embedded with a relative Markdown image link, meaningful
   alt text, and a caption identifying the diagram or page it depicts. A
   screenshot must be an actual capture or PNG render of the final `.drawio`
   source; do not substitute a separately drawn approximation.
3. A legend for the symbols, colors, boundaries, arrow directions, and line
   styles used. Explain how to start reading and which direction to follow.
4. A connected explanation of the problem, how the important relationships
   address it, and what the reader should retain. Use the diagram's names to
   orient the reader; explain meaning, ownership and consequences rather than
   restating every card. Cover decisions, failure, retry or review paths when
   they affect interpretation.
5. References linking to the editable `.drawio` source and the corresponding
   code, contracts, configuration, architecture decisions, or documentation
   that support the diagram. Identify the relevant page, component, step, or
   relationship for each reference. Label proposed behavior and assumptions
   explicitly; do not invent supporting references.

For a multi-page diagram, the guide must have a named section and its own
screenshot for every page. Use `previews/<diagram>-<page>.drawio.png` for those
images and identify the corresponding Draw.io page in each caption and
reference.

## Write an architecture reading guide

The guide helps readers understand the architecture through the diagram.
Detailed specifications remain in their owning design or contract documents.

- Open with the reader's problem, intended understanding and a short scope
  statement. Distinguish conceptual design from implemented behavior once;
  repeat a limitation only where omitting it would change interpretation.
- Order pages by learning dependencies, even when the editable source uses a
  different tab order. For a system/model guide, prefer system purpose →
  knowledge representation → use case → design/storage detail when that fits
  the reader's questions. Identify the actual page name in every caption.
- Give each page a short introduction before its image: a practical question
  or example and what to observe. Then explain how the key relationships
  resolve that question, ending with one or two sentences of architectural
  meaning. Why → How → Takeaway is a writing pattern, not mandatory headings.
- Introduce a technical term with a short explanation at first use. Keep the
  design vocabulary; spread new concepts across paragraphs instead of packing
  identity, granularity, evidence and governance rules into one sentence.
- Follow one coherent example where the pages support it. Label hypothetical
  values and history before using them; identify independent examples rather
  than inventing continuity between domains or reusing unrelated IDs.
- Explain distinctions that affect correct use, such as canonical records
  versus projections, evidence versus validation, or applicability versus
  access rights. Do not shorten away these invariants or unresolved questions.
- Put detailed identity/cardinality/retention rules, edge cases, decision
  status and general design limitations in supplementary notes or link to the
  owning specification. Preserve evidence locators and references needed to
  verify examples; avoid maintaining a second specification in the guide.
- Put a shared legend and supporting references where they aid reading without
  interrupting the story. Explain unusual connectors next to their use when
  needed. Never assign runtime ordering to a logical relationship.

Do not impose a word-reduction quota. Remove label-by-label narration and
repetition, then use the space needed for reasons, relationships and examples.
A guide-only edit does not require rewriting or rerendering unchanged diagrams;
check that its page references, images and explanations still match the source.

When diagram content changes, regenerate its screenshots and update its guide
and references in the same change. For a path-only reorganization, preserve
source and preview bytes and update all affected links. Inspect regenerated
screenshots for cropped labels, unreadable text, missing icons, and obstructed
connectors. Temporary files, external-only image links, and a screenshot without
an explanation do not satisfy this contract.

## Choose the smallest useful diagram

| Reader question | Diagram | Required information |
| --- | --- | --- |
| Where is the system boundary? | System or container architecture | Actors, owned components, external systems, and trust boundaries |
| What happens over time? | Sequence or workflow | Trigger, ordering, sync versus async calls, failure and terminal outcomes |
| What can a durable process become? | State diagram | Initial state, transition, recovery path, and terminal states |
| How does data move or persist? | Data flow or ER diagram | Producer, consumer, storage, and ownership or retention when material |
| How does logic branch? | Flowchart | Input, decision, failure path, and output |
| How is traffic exposed or protected? | Network diagram | Ingress, zone, routing, identity or security boundary, and egress |

Split a diagram when it answers more than one reader question or needs a
legend to explain ordinary arrows.

## Visual and semantic rules

1. Title the diagram with its reader question. Use left-to-right for requests
   and top-to-bottom for time or state changes.
2. Label a connector with an operation, event, protocol, or contract. An
   unlabelled connector is permitted only when one relationship type is
   obvious and used consistently.
3. Name and distinguish logical responsibility groups, data ownership,
   transaction boundaries, and deployment/trust/network boundaries. Use
   pastel dashed frames for logical groups and explicitly labelled, visually
   distinct frames for runtime boundaries; a group alone does not assign
   data ownership.
4. Use role labels even when a logo is present. A logo identifies a product;
   the role label states why it exists in the design.
5. Use a technology logo only when the technology is verified in current
   source, configuration, an approved architecture decision, or explicit user
   requirements. Use the semantic component when the implementation remains a
   choice.
6. Keep normal flow solid. Define dashed connectors in the legend: they may
   mean asynchronous, optional, control-plane or derived/projection links.
   A derived link alone does not imply asynchronous execution.
7. Show retry, failure, human review, and terminal paths only when they are
   part of the represented behavior. Do not imply reliability or authorization
   guarantees without source evidence.
8. Do not include credentials, payloads, customer data, production hostnames,
   internal addresses, or other sensitive operational details.

## Modern Technical Architecture

Preserve the established visual language while improving geometric precision:
rounded cards, Fluent icons, restrained blue/teal accents, pastel responsibility
groups, and controlled orthogonal connectors. Component styling and connector
geometry are independent: cards are softly rounded while connector bends
remain square.

### Geometry and routing

Place components on a 10 px grid. Use 20 px spacing increments and at least
40 px between adjacent components when the gap carries connectors. Align
component centers or edges along the main reading axis before routing their
relationships.

Every connector segment must be horizontal or vertical. On edges, set
`rounded=0` and `curved=0`; use explicit entry/exit anchors and waypoints to
control every bend. Use `edgeStyle=none;noEdgeStyle=1` with fixed anchors
and rectilinear waypoints, so automatic routing cannot
introduce different geometry. These edge settings do not apply to component
corners, icon artwork, or storage symbols.

Reserve routing lanes before placing labels. Keep parallel lanes evenly
spaced and use a direct route when it fits. Show a filled junction dot at a
real branch or merge. A crossing without a dot does not join the lines;
avoid such crossings in component and decision-flow views. In UML sequence
views, messages cross intermediate lifelines and terminate only at their
addressed participant or execution band.

Keep labels clear of nodes, bends, junctions, and other labels. A label must
not hide a route or imply a connection. Use the same line weight and
arrowhead dimensions throughout a view; use UML's open dashed reply arrows
only for their defined return-message meaning.

### Components and boundaries

| Meaning | Representation |
| --- | --- |
| Application component or processing step | White card with a thin neutral border, blue accent, Fluent role icon, component name, and short description. Use consistent 8–12 px corner radii and padding. |
| Storage engine | The same card structure with a teal accent and an identifying database/storage/retrieval icon. A cylinder is also suitable when used consistently within a view. Name the engine and its canonical, artifact, or projection role. |
| Decision | Diamond with explicit branch labels. |
| Branch or merge | Small filled dot centered on the routing intersection. Dots denote selectable-path routing, not mandatory concurrent execution. |
| Logical responsibility group | Light pastel background with a dashed neutral border, softly rounded corners, a group name, and a short scope description when needed. |
| Data ownership | State the owner and owned category in the storage label and owning specification. A logical group alone does not assign authority. |
| Database transaction in a sequence | Teal-filled narrow solid band on the database lifeline with a nearby transaction label. It encloses only the changes committed atomically, such as records, change log and transactional enqueue. |
| Deployment boundary, when needed | Solid 2 px rectangular frame labelled `«deployment»` and described in its guide. Its heavier border distinguishes it from a logical group and the narrow transaction band. Physical topology must have its own supporting decision. |

Use the local component library as the visual baseline. Keep Fluent regular
icons at a consistent size, normally 28–40 px for components, and embed them
so the source remains self-contained. Preserve their notices as required by
the deliverable contract. Icons identify responsibilities; accent colors
identify role categories. Nest cards inside a group only when that group
communicates a responsibility boundary.

In sequence views, keep participant cards aligned, lifelines evenly spaced,
and messages on fixed horizontal rows. Compact phase annotations can
distinguish phases such as artifact publication, commit, and projection sync.
A phase annotation does not define an ownership or transaction boundary.

### Typography and color

Use Arial or the diagram tool's matching sans-serif fallback. Use
28 px for the diagram title, 22 px for component/group names, and
18 px for descriptions, annotations, and connector labels. Give names and
descriptions separate text regions with enough height for their actual
wrapping. Keep technical annotations that clarify consistency, transactions,
or access; move extended explanations into Markdown.

| Element | Value and meaning |
| --- | --- |
| Canvas and card fill | White, `#FFFFFF`. |
| Text and borders | `#0F172A` names, `#526177` descriptions, `#CBD5E1` card borders, `#94A3B8` group borders/lifelines. |
| Application and execution | Blue `#0369A1` accents; light blue `#EFF6FF` for icon backgrounds and relevant annotations. |
| Storage, authoritative records, permitted results | Teal `#0F766E`; pastel `#F0FDFA` for groups and icon backgrounds. |
| AI responsibilities | The library's purple palette, when an AI responsibility is shown. |
| Platform and named boundaries | The library's slate palette. |
| Database transaction | `#CCFBF1` fill with a teal solid border and label. |
| Failure or denied path | Red `#B91C1C` with pale red `#FEF2F2`; retain a textual decision label. |
| Connectors and lifelines | 1.5 px normal connectors, 1.2 px subdued lifelines; use blue/teal/red according to the operation or path. |

Solid and dashed arrow meanings belong in each reading guide. For example,
dashed arrows may denote asynchronous projection flow in a component view
or replies in a sequence view when the guide defines those meanings.
Geometry and labels must remain sufficient to read a grayscale copy.

### Documentation layout and maintenance

Keep the canvas close to its content, with balanced outer margins and a
clear main reading axis. Use a title and concise scope line, aligned cards,
and space for routing lanes. Keep useful technical annotations compact.
Put page identity, design status, detailed explanations, and legends in
Markdown; extra page furniture should not displace technical content.

Recheck explicit waypoints when adding or resizing a component. Preserve
the view's routing lanes rather than relying on automatic layout
to repair them. Keep authoring rules in this guide; reader-facing documents
should explain architecture, reading order, and visual meanings.

## Completion checks

- The editable `.drawio` source opens and every copied component remains
  visible without files outside the repository.
- Every component and boundary has a role or owner label.
- Every connector has a clear direction and meaning.
- The diagram agrees with the current source or labels an unverified design as
  a proposal.
- The guide leads from the reader's question through the important
  relationships to their architectural meaning, with an introduction before
  each image, a legend, reading order and relevant source references.
- Technical terms have context; example facts and assumptions are distinct;
  detailed specifications and general caveats do not interrupt the main flow.
- Every page has a readable screenshot embedded in the guide; each screenshot
  matches the final editable source and has a caption and meaningful alt text.
- Guide links and image paths resolve to the intended files or references.
- Inspect each final PNG at native resolution and at a 960 px reading width.
  Check label clipping, card/group containment, crossings, junction dots,
  and frame/transaction meanings.
- Check exported SVG connector paths by edge ID for horizontal/vertical
  segments and absence of curves. Rounded card outlines and Fluent artwork
  may contain curves; those are separate from connector geometry.
- Do not mark a diagram complete or hand it off as finished if its guide,
  screenshots, or references are missing or stale. Report the missing artifact
  when rendering or verification is blocked.
