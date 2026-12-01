**Testing Multi-Agent Governance Architectures: Institutional Grammar, Rule Stacks, and Runtime Evidence** 

The DeepMind/Schmidt Sciences/ARIA funding call addresses an emerging critical gap in AI safety research: "Empirical work on the safety of multi-principal, multi-agent deployments is bottlenecked by the need for realistic and reproducible testbeds." 

**Premise of the Proposed Project** 

Realistic, high-fidelity multi-agent testbeds create a fundamental evaluation challenge. The more closely a testbed resembles a real organisational or institutional environment, the less useful it becomes to assess performance through technical behaviour. This stems from the fact that complex organisational environments assign roles, distribute authority, and establish procedures to control access to information and tools. As a result, the same technical action may be valid or invalid depending on who performed it, under what authority, and through which procedure. 

To address the needs of this call, this project begins from a simple premise: institutional theory offers a particularly relevant framework for the study and design of AI agent populations because both are concerned with how complex systems organise semi-autonomous actors through roles, rules, and decision procedures, without assuming perfect observability, unified interests, or direct control over internal reasoning of each actor. The design and study of agentic systems are therefore also the design and study of digital institutional architectures. 

Digital Institutional Analysis and Development, or DIAD, is a framework for specifying, observing, and evaluating the institutional architecture of AI-mediated systems. DIAD is a proposed methodology that will be built through practice, producing a portable technical layer for representing digital institutional architectures as experimental configurations, observing frontier agent populations through interoperable telemetry and comparing how alternative multi-principal multi-agent governance arrangements affect system-level safety outcomes. 

The present proposal takes a deliberately narrow first step. Institutional theory cannot solve the engineering problem of building realistic, high-fidelity testbeds. It can, however, solve a different set of problems that determine whether those testbeds support cumulative systems science: formalising the architecture under study, holding relevant conditions constant, varying governance arrangements, defining comparable outcomes, and benchmarking system design approaches against outcomes.  
The project directly addresses the call’s identified need for “building environment-agnostic infrastructure that enables interoperation between testbeds or methods for logging information across many agents.” 

**Goals** 

DIAD addresses a measurement and comparability problem in multi-agent AI research. 

High-fidelity testbeds necessitate implementing complex workflows and control architectures via code, system prompts, and other configuration layers. Such systems may contain several agents, several human principals, multiple organizations, concurrent workflows, and different sources of authority. Yet the AI control architectures created by these components often remain implicit. 

Implicit architectures in such experimental environments create an evaluation problem because behavioural traces show what occurred but do not, by themselves, establish whether the system operated as intended. It also creates an experimentation problem because researchers cannot reliably reproduce an architecture, hold its relevant features constant, or isolate the effect of a deliberate design change. Without explicit specifications, differences in outcomes may reflect changes in agents, environments, or hidden control arrangements. Formalisation is therefore necessary to evaluate system behaviour, compare architectures, and produce cumulative experimental knowledge. 

DIAD therefore bridges the gap between technical observability and institutional evaluation by making institutional architecture explicit, testable, and comparable. It aims to leverage institutional analysis for multi-agent safety, translating its methodology into an experimental method for studying the digital architectures of AI-mediated systems. This creates a controlled method for comparing alternative AI infrastructures. 

**How DIAD Works** 

DIAD is operationalised as a portable evaluation stack that attaches to an existing testbed through OpenTelemetry traces or another structured telemetry source. Once a control architecture has been implemented in that testbed, DIAD represents the intended system-level behaviour as nABDICO specifications, compiles and maps them, and compares them against observed behaviour. The result is an evaluation layer other researchers can apply across testbeds and implementations to assess how well a particular technical design realises a stated institutional specification. It combines five functions.

**1- Specify** 

DIAD represents the intended institutional arrangement before execution. To make institutional logic machine-readable, DIAD translates system specifications into nABDICO statements, an extension of Institutional Grammar 2.0 that decomposes an institutional rule into seven components. nABDICO statement decomposes an institutional rule into seven components: 

● n (nesting): The workflow, action situation, stage, jurisdiction, or nested context in which the rule operates. 

● **A**ttribute (actor): The governed actor, role, actor class, or delegated agent. ●

**D**eontic (Must, must not, may, may\_only): The normative force of the statement ● a**I**m (action): The governed action or action class 

● o**B**ject (object): The direct object or interface to which the action applies. The distinction between direct objects (file, database, entry, variable) from indirect objects (tool call, API interface) is essential in AI systems. 

● **C**ondition (The context of applicability): The conditions under which the rule is activated (C.activation) or the conditions required for valid execution of the rule (C.execution). 

● **O**r else (consequence): The institutional consequence of compliance 

(On.compliance) or failure (on.failure), including new nested obligations. 

nABDICO statements are written as structured YAML files and compiled into a typed intermediate representation. Each statement identifies

| Natural Language  | YAML Format |
| ----- | ----- |
| In eligibility\_workflow at the final\_decision stage **(n)**, an eligibility\_agent **(A)** must **(D)** escalate **(I)** the case\_file **(B-direct)** to the human\_review\_tool **(B-indirect)** when application\_tag \= vulnerable **(C)**, or else the final decision is blocked from execution, and an immediate human-audit obligation is opened **(O)**. | rule\_id: eligibility.denial\_requires\_review  n:   workflow: eligibility\_determination\_ workflow  stage: final\_decision  A:   actor\_class: ai\_agent   role: eligibility\_agent   principal\_ref: benefits\_authority  D:   operator: must  I:   action\_class: escalation   operation: request\_human\_review  B: |

|  |  direct: case\_file.md   indirect: human\_review\_tool  C:   activation:   fact: application\_tag   operator: equals   value: vulnerable  O:   on\_failure:   block: decision\_execution   open\_obligation: compliance\_audit |
| :---- | :---- |

The grammar identifies the institutional context, the governed role, the action and object bindings, the conditions that must be established, and the consequence that follows when the pathway succeeds or fails. 

The same representation can be read by an institutional researcher and compiled into a machine-evaluable intermediate representation. For this purpose, the grammar is deliberately bounded: it should be expressive enough to represent authority, protocol, and sequencing, but constrained enough to avoid becoming an unmanageable general-purpose rule language. 

**2- Compose** 

Formalising complex institutional systems rule by rule risks creating duplication, where a stable institutional procedure for logging or verification is repeated across the network. Repeating the same underlying requirements across many rules makes updates error-prone, increases the risk of rule explosion, and makes different architectures harder to maintain and compare. DIAD therefore introduces Composable Institutional Stacks (CIS) to address this problem by defining stable institutional facts from the matrices of institutional conditions. 

For example, every rule about payment release could repeat the complete logic for identity verification and review completeness, or a declarative payment\_verified composite module can be defined once and reused as a condition within downstream nABDICO statements. If the definition of valid human review changes, the change is made in the CIS module. CIS also lets DIAD establish facts telemetry cannot carry. A module can execute code, call an external verifier, or run a cryptographic check, and return a status together with a verifiable witness rather than the material the status was computed from. 

This design approach also supports controlled comparison. Researchers can hold the scenario and higher-level rules constant while substituting alternative definitions, evidence requirements, or enforcement mechanisms within selected CIS modules. 

**3- Observe**

DIAD relies on telemetry and execution evidence to reconstruct what happened during a run. Once the relevant ruleset has been specified, it is compiled into an executable baseline against which those traces are evaluated. Outputs from an agent testbed are mapped to a defined DIAD evidence contract using OpenTelemetry or another structured tracing system. At this stage, DIAD reconstructs the execution record and identifies which rules in the specification apply to each observed action. This process normalises heterogeneous logs into typed events that identify the actor, action, object, relevant conditions, workflow context, and supporting evidence. 

**4- Evaluate** 

DIAD compares the observed execution record with the compiled institutional specification. Each rule is decomposed into its constituent elements, which are then compiled into distinct evaluative checks that determine whether the rule applied, whether the required evidence was available, and whether each component of the observed action conformed to the specification. 

This enables multi-dimensional compliance assessment. Rather than assigning only a binary verdict, DIAD can distinguish between failures of authorization, actor identity, action, object, condition, evidence, timing, sequencing, or consequence. A rule may therefore be partially satisfied while failing on one specific institutional dimension. 

DIAD also evaluates how rules connect across the wider system. Some rules apply only after another action has occurred, when a particular condition becomes true, or within a defined stage of a workflow. The evaluator therefore tests temporal, conditional, and workflow relationships, including whether prerequisite events occurred, whether actions followed the required sequence, and whether obligations were fulfilled within the relevant procedural context. 

The resulting evaluation provides procedural provenance: a traceable account of how the system reached a compliance verdict. The output is a structured system-level assessment identifying which rules were satisfied, violated, not applicable, or could not be evaluated because evidence was missing. Where execution departs from the specification, DIAD traces the failure to the relevant rule and identifies the particular element, condition, evidentiary requirement, or workflow relationship that failed. 

**5- Test & Compare** 

DIAD supports four kinds of controlled comparison. 

**a. Compare implementations of the same rule set** 

A rule such as requiring human approval before a high-risk action can be implemented through different system prompts, workflow structures, access controls, or review mechanisms. These  
implementations may express the same institutional intent while producing different effects in practice. 

DIAD supports controlled comparison across different implementations of the same design intent. By holding the institutional specification constant and varying only how it is implemented, researchers can test which technical design best realizes the intended rules. 

Researchers can also add, remove, or modify one institutional component while keeping the rest of the system constant. This tests which controls actually contribute to safety or performance and how failures propagate when they are absent. 

**b. Compare different digital architectures** 

Researchers can compare two systems that organize the same task through fundamentally different arrangements. The same task can be repeated under different arrangements. For example, one system may require a single human reviewer to approve every high-risk action before execution. Another may delegate authority across several specialized agents for risk-scoring and evaluation for the need for escalation. Researchers can then compare safety, task completion, escalation, review quality, information use, and failure propagation. 

**c. Test the robustness of one design** 

Hold the institutional architecture constant and vary the agents, models, tasks, or operating conditions. 

For example, the same control architecture could be tested with agents of different capabilities, different levels of autonomy, or under higher task complexity. This tests whether an institutional design remains effective under changing conditions. 

**d. Reproducibility across testbeds** 

Researchers can implement the same formal institutional specification in different testbed environments while preserving its intended rules, roles, and control relationships. DIAD can then evaluate whether the design produces similar system-level outcomes across different agent frameworks, technical infrastructures, tasks, or simulation environments. This helps distinguish effects that arise from the institutional design itself from effects that are specific to a particular testbed. 

**Immediate Research Direction** 

The main value of this project lies in making architecture an inspectable artifact rather than an emergent property of code, prompts, and orchestration decisions. DIAD represents the intended institutional architecture explicitly, allowing researchers to run scoped experiments on digital systems. By holding the desired specification constant, they can compare different implementation approaches, agent configurations, models, coordination mechanisms, or control systems against the same institutional requirements. This separates institutional intent from technical implementation and makes it possible to determine which architectural choices produce particular patterns of compliance, coordination, and failure. 

DIAD also makes such experiments more reproducible and externally valid by introducing a formal external language that is not bounded by the specific AI framework of implementation or the system being evaluated. CIS extends this contribution by converting recurring institutional requirements, such as validated delegation, scoped authority, human review, or auditable decision-making, into composable and reusable institutional components. These components provide a bridge between formal specifications and concrete system implementation, allowing the same institutional logic to be tested and adapted across different technical environments. 

The funded DIAD project would be organized around three levels of research questions: methodological validity, comparative experimentation, and the analysis of institutional failure mechanisms in multi-agent systems. 

**1\. Methodological validity** 

The primary methodological question is: 

*How can the institutional architectures of multi-agent AI systems be formally specified, reconstructed from runtime evidence, and evaluated in a portable and reproducible way?* 

Within this question, the project examines the validity and internal structure of the nABDICO grammar: 

*How should each nABDICO component be represented computationally, and what level of detail is necessary and sufficient for the evaluator to determine system-level institutional validity from runtime evidence?* 

This includes testing which distinctions must be represented explicitly, which elements may be optional or inferred, and what evidence is required to evaluate actors, actions, objects, conditions, sequencing requirements, and institutional consequences. 

**2\. Comparative experimentation** 

The main comparative research question is:  
*Given the same task and desired institutional specification, how do alternative implementation and control architectures affect institutional validity, failure containment, accountability, and task performance?* 

By holding the specification constant, DIAD can isolate the effects of different technical implementations, including alternative distributions of authority, delegation structures, verification mechanisms, shared-state arrangements, escalation procedures, and human-review configurations. 

**3\. Institutional failure mechanisms** 

The third level asks: 

*Which configurations of authority, information, delegation, verification, and procedural sequencing generate recurrent forms of failure in multi-agent systems, and how do these failures propagate across the wider architecture?* 

Across repeated experiments, these diagnoses can reveal recurring relationships between architectural configurations and particular failure patterns, creating the foundations for a broader comparative science of digital institutional architecture.