# Mi Cazuela Restaurant Staffing Simulation

University of Ottawa · CSI 4124 / SYS 5110 · Foundations of Modelling and Simulation · Fall 2026 · Group 1

Can Mi Cazuela increase its nightly profit by adding a third waiter? The team built a discrete-event restaurant model in Python using the course's ABSmodPy framework. We fitted customer spending to 300 observed bills and compared two- and three-waiter staffing over 1,000 paired simulated evenings. Each pair shared the same arrivals, service times, and customer spending.

Under the model assumptions, a third waiter served more groups and reduced waiting, but lowered mean nightly profit by **$85.15** (95% paired confidence interval of **−$88.52 to −$81.77**). The Weibull spending sensitivity analysis led to the same staffing recommendation.

## Team and contributions

**Macintosh (Zhixing) Chen (@HangOnStill) — team leader, owner of project-goal integration, and simulation coordinator.** I coordinated the simulation work and kept the conceptual model, fitted inputs, verification and validation, staffing experiment, and final report aligned with the project's profit question.

| Teammate | Contributions |
| --- | --- |
| Oscar (Tsz Kit) Law | Simulation modelling, experimental design, and output analysis |
| Hussein Abou Hamad | Problem description, conceptual modelling, and verification |
| Emilee Wang | Problem description, data modelling, and validation planning |

## Repository contents

| File or folder | Purpose |
| --- | --- |
| [Mi_Cazuela_D3_Group1.ipynb](Mi_Cazuela_D3_Group1.ipynb) | Final notebook with input modelling, the restaurant simulation, verification and validation, and the paired staffing experiment. |
| [CSI4124_Mi_Cazuela_D3_Group1.docx.pdf](CSI4124_Mi_Cazuela_D3_Group1.docx.pdf) | Final report, including the conceptual model, results, and data-modelling annex. |
| [CSI4124_Mi_Cazuela_Deliverable2_Data_Modelling_Code.ipynb](CSI4124_Mi_Cazuela_Deliverable2_Data_Modelling_Code.ipynb) | Original notebook used to explore and fit the customer-bill distribution. |
| [bills_case1.dat](bills_case1.dat) | The 300 bill observations supplied with the case. |
| [absmod/](absmod/) and [pyproject.toml](pyproject.toml) | Unmodified ABSmodPy 0.1.0 course framework by Guillaume St-Onge, adapted from Gilbert Arbez's ABSmodJ, and its package metadata. |

## Run the notebooks

From the repository root, use Python 3.10 or newer and install the notebook dependencies in your Python environment.

```shell
python -m pip install jupyterlab numpy pandas scipy matplotlib seaborn
python -m jupyterlab
```

Open `Mi_Cazuela_D3_Group1.ipynb` and select **Run All Cells**. Keep the notebook, `bills_case1.dat`, and the `absmod/` package together in the repository root. The notebook writes tables and plots to `mi_cazuela_absmod_results/`. The Deliverable 2 notebook can also run from the root using the same data and environment.
