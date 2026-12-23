Feel free to push back on any of the comments below.

3.1 Fluid
"On the OpenFOAM releases used,
the non-orthogonal correction of the wall-normal velocity gradient in the moving-wall conditions
evaluates to zero; the resulting viscous-traction error vanishes at a steady state and changes the
transient FSI3 QoIs by at most 0.37% on a coarse mesh (Appendix D)."
Did we not fix this? i.e. did we not enable non-orthogonal corrections at the fluid interface? we definitely have them in the solid.

"the Mok cavity uses a uniform
diffusivity and no non-orthogonal correction in the mesh equation, which the motion solver would
lag by one coupling iteration."
This seems strange that we do this - why not do the same as others?
Also, the entire "Mesh motion." paragraph seems like a lot of details which seem not needed (or distracting here). I am wondering if we create an appendix for all case settings, e.g. discretisation schemes, mesh motions schemes - that would shorten the main text and make it more readable. What do you think?

3.2 Solid
"The total
Lagrangian solids take the deformed area of a traction boundary, J|F−TN|, from the adjacent cell,
an O(h) error; the optional face evaluation that removes it is used for the manufactured solution,
the flexible-bottom cavity, the blob in treacle and Turek–Hron FSI3 (Appendix D)."
A reviewer will wonder why are we not using the optional approach everywhere - and I am wondering the same?
Also, if this introduces a first order error, how come our results were not first order?
Anyway, it seems strange to state this here.

3.4 Coupling algorithms
"and the tip displacement of
the beam in cross-flow by +0.9% on a mesh coarser than L1 and−0.2% on that mesh refined; the
Hessenthaler flap was recomputed with the full form, which is now its primary solution"
This sounds like the Hessenthaler case used a different form (which the reviewer knows nothing about) and now we updated it - our text should NOT refer to previous versions of our cases - they are almost always irrelevant to the paper (unless we want to highlight the importance of some change). We should state the approach we finally used and not give the history of the case development.

In Section 3, under **Robin–Neumann**, the manuscript states:
> The Robin condition changes the iteration, not only its speed, so converged Robin–Neumann and Dirichlet–Neumann solutions need not agree to the coupling tolerance (Section 4.1).
Please clarify precisely what is meant by this statement. Presumably, if both coupling procedures solve the same discrete equations, they should recover the same solution as the iterative tolerances approach zero. Is the claim that the Robin–Neumann implementation actually modifies the discrete interface equations, resulting in a different fixed point, or simply that differences remain at finite iterative tolerances? If the former, identify the specific terms responsible and explain why the differences persist at full convergence. Please check the implementation and relevant references as necessary.
Regardless of the outcome, revise this passage and any related statements elsewhere in the manuscript to make the distinction between iterative and discretisation differences explicit.
Page 11 states the same point "where the
Robin–Neumann scheme modifies the discrete interface condition [31], it is not expected to agree
with IQN-ILS to the coupling tolerance."

"OpenFOAM release and platform are recorded with each result" => and also the solids4foam release/commit.

Review the discussion of iterative and coupling errors in Section 4.2 (pp. 12–13), particularly the paragraph ending with “An audit of the solver logs of these studies found steps accepted with \(r_1\) above the tolerance in every audited benchmark...”.
Given that the all-measure convergence criterion has been identified as more appropriate for verification, why is it not used consistently throughout the paper? Assess the feasibility and necessity of recomputing the remaining cases using the stricter criterion, distinguishing cases where iterative errors have already been demonstrated to be negligible from those where uncertainty remains.
Regardless of whether further simulations are required, substantially streamline this discussion. Present a coherent verification methodology rather than a retrospective account of how deficiencies in earlier simulations were discovered. Retain the scientifically important finding regarding the limitations of the default convergence criterion, but remove unnecessary investigative language such as “an audit of the solver logs”.

Review the entire manuscript for language that reflects the historical development of the numerical studies, previous versions of the manuscript, or decisions made during the research process. Where this history has no scientific relevance, replace it with a direct description of the final methodology, numerical configurations and findings. The manuscript should be written as a self-contained research article for a first-time reader, rather than as an evolving project report. Preserve historical information only where it contributes to a scientific finding, explains a necessary methodological choice, or is important for reproducibility.

"Cardiff and Batisti´c [34]"
this citation needs to be updated -> see the latest version of the article on github.com/philipcardiff where there are more than 2 authors

In Table 2, the meaning of the “Solid” column, with entries “small” and “large”, is unclear. I understand this to distinguish between the small-strain and finite-strain solid formulations employed, rather than the actual magnitude of deformation in each benchmark. Please confirm this interpretation and retain the compact column heading and entries, but explicitly define them in the table caption. Also check that all entries are consistent with the solid formulations actually used.

5.1.1
"made consistent with zero net flux in this enclosed domain by subtracting the mean of the prescribed
gradient; the flux treatment of Section 3.4 with the face-based viscous term instead changes the
frequencies by at most 2.4 ×10−7 relative and the ratio errors by at most 2.4 ×10−5 percentage
points."
why use the mean subtraction method at all if we already checked the more correct condition?

1. IQN-ILS failure in the manufactured solution
In Section 5.1.3, the manuscript states that IQN-ILS did not complete the manufactured solution benchmark, with Appendix D describing residual stagnation with filtering enabled and inverted solid cells with filtering disabled.
Given that Aitken relaxation successfully solves this problem, I am surprised by the lack of robustness of IQN-ILS. Please assign a separate sub-agent to investigate this failure, establish its underlying cause, and identify and test an appropriate fix. Consider secant filtering, history reuse, conditioning of the least-squares problem, relaxation parameters and update safeguards. As this is a relatively inexpensive benchmark, it provides a good opportunity to improve the general robustness of the solids4foam IQN-ILS implementation. Update the manuscript and benchmark results based on the findings.

2. Temporal convergence of the manufactured solution
In Section 5.1.3, under the temporal convergence results, the manuscript states:
“There the fluid differences approach a floor that decreases with the mesh size [...] and its cause has not been identified (solids4foam issue #843).”
Please clarify precisely what is happening here. Are the temporal solution differences approaching a non-zero plateau at fixed spatial resolution, such that the observed temporal order approaches zero, or are they converging at a reduced but non-zero order? These are fundamentally different observations.
I also understood that the flux-consistent outlet boundary treatment addressed a temporal convergence issue. Please clarify whether the behaviour described here is a separate unresolved issue, and investigate whether subsequent improvements to the implementation have already resolved it.
Regardless of the outcome, revise the paragraph to clearly communicate the scientific finding and its implications for verification. Remove the reference to the GitHub issue from the main text; the manuscript should present the numerical methodology, findings and limitations directly, rather than documenting the internal development and debugging history of solids4foam.

Please review Section 5.1.3, particularly Table 6, Fig. 4 and the discussion of ddtCorr.
- Clarify the distinction between the near-second-order convergence reported in Table 6, the reduced temporal orders of the fluid fields, and the first-order spatial convergence of the interface face pressure. Ensure that the key findings accurately reflect these qualifications.
- Reconsider Fig. 4(c). It is a numerical configuration sensitivity study rather than a convergence plot and is difficult to interpret alongside Figs. 4(a) and (b). Consider removing it or moving it to the appendix and retaining only the scientifically important observations in the main text.
- Explain why ddtCorr is disabled for the primary manufactured-solution results. The manuscript itself reports good temporal convergence with the correction enabled. Unless there is a compelling reason otherwise, I would prefer to verify the standard numerical formulation recommended for practical simulations, rather than introduce verification-specific settings. Assess whether the primary results can be replaced with results using the standard configuration.
- Describe the face-flux time-derivative correction in general numerical terms in Section 3, rather than relying on OpenFOAM-specific terminology
- "The solver settings fall into three classes (Fig. 4c)." - reconsider this paragraph - retain only the scientifically important observations.
- "The number of outer correctors is a legitimate option of the benchmark: " surely this is just a measure of iteration error and can be resolved by using residual control for the fluid or even by ensuring the FSI tolerance is sufficiently tight. I do not like adding user-chosen-parameters if they are not needed.
More broadly, I think the manufactured solution should establish that the recommended general-purpose FSI formulation is accurate, rather than establish that second-order accuracy can be obtained by selecting a particular combination of benchmark-specific solver settings.

Throughout Section 5.1.3, including the figure captions and key findings, please remove or clarify references to the “normal start-up”, “default fluid configuration” and similar terminology. These expressions assume familiarity with the historical development of the benchmark and earlier numerical configurations.
Describe the actual initialisation procedure and numerical formulation explicitly where scientifically relevant, and subsequently refer to them only where necessary. Avoid referring to a configuration as “default” unless it has been clearly defined and the distinction is important to interpreting the results.
Apply the same editorial principle throughout the manuscript. The paper should present a self-contained, coherent methodology rather than require readers to understand the history of the numerical investigations or the default settings of a particular software implementation.

In the collapsible channel benchmark description (Section 5.2.1), the manuscript states that “the pre-stress, which a continuum cannot carry, is removed”. This is incorrect: continuum solid formulations can accommodate pre-stress through an initial stress field, an initial deformation gradient or a preloading procedure. Indeed, solids4foam already supports pre-stressing for arterial simulations.
I am happy to retain the initially stress-free configuration of the modified benchmark, but please revise the justification appropriately without implying a fundamental limitation of continuum mechanics. Also check Table 18 and any related statements elsewhere in the manuscript for the same misconception. Distinguish the omission of pre-stress as a modelling choice from the genuine numerical challenges associated with a massless wall in partitioned FSI.

I agree. I checked the manuscript, and the 0.28% figure does not appear to be substantiated elsewhere. It is also unclear whether this refers to the difference in peak displacement or the maximum difference between the displacement histories normalised by the peak displacement.

In Section 5.2.1, the description of the collapsible channel states that assigning the fluid density to the solid rather than treating it as massless shifts the response by 0.28% of the peak. Please substantiate this quantitative claim. I recall that a solid-density parameter sweep was performed and that a massless-wall solution was also obtained using the quasi-monolithic formulation. Clarify how the 0.28% difference was calculated, including the error measure and reference solution. Provide the supporting results in an appendix, if not already present, and include an appropriate cross-reference in the main text.
More generally, ensure that similarly specific quantitative claims throughout the manuscript are supported by presented results or appropriate references.

In Section 5.2.1, the collapsible channel simulations use the either-measure coupling convergence criterion and the acceleration-only interface pressure condition. Given that the manuscript recommends the stricter all-measure criterion and the full interface pressure condition, please assess the cost of recomputing these results using both recommended settings.
If computationally inexpensive, replace the primary results with the recomputed ones and remove unnecessary discussion of the earlier configurations. Retain comparisons with the alternative settings only where they provide a scientifically useful finding.
Apply this principle throughout the manuscript: where practical, use a consistent, recommended numerical formulation across the benchmark suite, rather than retaining historical configurations and repeatedly demonstrating that correcting them has a negligible effect. This should improve both the scientific coherence and conciseness of the paper.

In Section 5.2.1, under “Reference solution”, please replace the terminology “open-loop replay” and “its replay” with an explicit description of the prescribed-load comparison between the continuum and beam models. Clarify which coupled simulation provides the fluid loading and how the loading is transferred to each structural model. Also clarify why this is described as a lower estimate of the model-form difference, as it is not obvious that removing the fluid–solid feedback necessarily gives a smaller difference. Avoid using the term “replay” elsewhere in the manuscript unless it is explicitly defined and necessary.

In Section 5.2.1, the coupling-tolerance study reports a maximum sensitivity of 0.016% of the peak displacement, but also mentions an anomalous run with all tolerances tightened that differed by 0.99%, which could not be reproduced with ostensibly identical inputs.
Please investigate this discrepancy thoroughly. Establish whether the runs were genuinely identical in terms of executable, initial fields, numerical settings, parallel configuration and execution environment. Repeat the relevant simulations as necessary and examine their solver histories and intermediate results to identify where the discrepancy originates.
An unexplained, non-reproducible difference substantially exceeding the estimated iterative and spatial errors is concerning in a verification paper and cannot simply be dismissed as an outlier. Resolve the issue if possible, update the results accordingly, and revise the manuscript to communicate the established findings rather than narrating the history of anomalous simulations. If the discrepancy remains unresolved, explicitly assess its implications for the reported numerical uncertainty.