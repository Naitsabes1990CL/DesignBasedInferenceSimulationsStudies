# CLAUDE.md

Repository that generates de acompanying simulation studies for Seba & Rai working paper. 
This file applies to any human or AI contributor working in this repository.

## 1. Purpose 

This repository serves as a template to compare different standard error specifications for the empirical section of the working paper. For this purpose we should construct two interacting python modules: An assignment mechanism class which generates Simple Randomization, Cluster Randomization & Switchback-based Randomization, then for each assignment mechanism a specific outcome model which generates either constant or heterogeneous treatment effects for the treated units. Then for each generated data set we should estimate the treatment effect based on different ways to compute the difference in means estimator: OLS and OLS + FE with and without clustered standard errors.

## 2. Comparisons

For each assignment mechanism:
    1. Define the SE specification: non-clustered, clustered at the correct level, clustered at the wrong level, clustered based on the design (ie: assignment mechanism).

    2. Define the comparison tool: OLS or OLS + FE.

Then for each feasible assignment we run N iterations of the estimation model with the SE specification and store the results in a dataframe or other data structure to report summary statistics and distributions.

## 3. Data Generating Process 

For the data generating process generate an ad-hoc outcome model Y = b0 + b1 * D + b2 * X + error were:
    1. Y is drawn from N(mu, sigma) tuneable.
    2. D is the treatment assignment indicator (ie: dependant on the assignment mechanism).
    3. X set of covariates which can be used to:
        3.1 Cluster the standard errors (ie: some hierarchical structure for instance flights, and routes and markets. Within a market there are N routes and within a route there are M flights at each time period).
        3.2 Lin's regression adjustments with covariates. Note that this means we can either generate some ad-hoc covariates drawn from a specific distribution (also Gaussian) and categorical type X's to represent the hierarchy between units.
    4. Error term generated from a given Gaussian.
   
## 4. Expected Outcome
    1. We should be able to compute a summary table were for each type of assignment mechanism we can explore the effect of the standard error specification on each estimand of difference in means (OLS & OLS + FE).
    2. We should have access to the full stack of results (for each iteration) to be able to compute distributions and summary statistics.

## 5. Constraints
    Always try to use the measurement-lib internal methods if you can't then use python libraries which are compatible with the requirements.txt libraries, for regressions try to use: measurement-lib -> pyfixest -> statsmodels in that order.
