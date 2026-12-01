# CausalIQ Core - Development Roadmap

**Last updated**: December 1, 2026  

This project roadmap fits into the [overall ecosystem roadmap](https://causaliq.org/projects/ecosystem_roadmap/)

## 🚧 Under Development

None 

---

## ✅ Implemented Releases

### v0.8.0 R and Java Integration [December 2026]

- subprocess-based Rscript session management
- bnlearn graph utilities (CPDAG conversion, structural comparison, BN import)
- Java integration
- PRODUCE, MAP and AGGREGATE ActionPatterns
- Support Python 3.10-14, with 3.12 as default, and [obey development guidelines.](current_task.md)

### v0.7.0 Randomised Filters [April 2026]

- **`random()`** function support in filter expressions.

### v0.6.0 Optimal DAG [March 2026]

- **optimal DAG**: greedy extraction from PDG
- **ActionPattern enum**
- **template method pattern** for action providers.

### v0.5.0 Aggregation Workflows [March 2026]

- **PDG**: Probabilistic Dependency Graph of edge type probabilities
- **filter expressions**
- **metadata-driven weighting**

### v0.4.0 Caching Infrastructure [February 2026]

- **token-based caching**
- **object (de)compression**: of JSON and GraphML


### v0.3.0 - Bayesian Networks [December 2025]

- **BN class**
- **for local probability distributions**
- **BN i/o**: DSC and XDSL BN file formats.


### v0.2.0 - Graphs [November 2025]

- **SDG**: (general graph)
- **PDAGs and DAGs**
- **graph i/o**: Tetrad and Bayesys graph file formats

### v0.1.0 - Foundation [November 2025]: 

- **Initial package creation**
- **shared utility capabilities**: mathematical, random numbers and enums etc.


*See Git commit history for detailed implementation progress*


## 🛣️ Upcoming Implementation

- none planned

---

**Dependencies**: None (this is the base layer)
