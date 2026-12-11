## What this does not show

The results come from one simulated network with known structure: 20
routes, linear spillover of fixed strength, Gaussian noise and a
carryover whose form we chose. A real network can leak through
connecting passengers or fleet rotations that cross any clustering, and then
the clustered designs lose more than 1.5 %. Flight effects in world H
are unrelated to geography; effects that differ by region would make
cluster-level designs noisier. We used only the Horvitz-Thompson
estimator from the paper. Adjusting for each flight's level with data
from before the experiment could make complete and cluster randomization
much more precise, and we did not test it. Every rate is estimated from
1,000 runs, so a rate near 5 % carries a standard error of about 0.7
points.

## Code

Everything here, from the network to the figures, is in the public repository [DesignBasedInferenceSimulationsStudies](https://github.com/Naitsabes1990CL/DesignBasedInferenceSimulationsStudies). `python -m src.run_study` reruns the study and `python -m src.make_figures` redraws every chart in this post. Five notebooks walk through the network, the designs, the identifying assumptions, the estimators and the results. The design and the estimator follow Bojinov, Simchi-Levi and Zhao, "Design and Analysis of Switchback Experiments", *Management Science*, 2023.
