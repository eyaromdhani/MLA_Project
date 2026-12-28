# Breast Cancer Diagnosis with an Artificial Neural Network

Can a computer use measurements of a breast mass to tell whether it is **benign** (not cancer) or **malignant** (cancer), and explain why?

We train an Artificial Neural Network (ANN), tune it with the **Taguchi method**, test the same approach on two external datasets, and give each patient an **explained risk score**. The project is inspired by [Rahman et al. (2021)](https://doi.org/10.7717/peerj-cs.344).

> Student project (ESPRIT, Machine Learning). It is not a medical device: the doctor always decides.

![Architecture of the automated pipeline](results/architecture.png)

## Objectives

| Business objective | Data science objective | Result |
|---|---|---|
| **BO1**: tell benign from malignant tumors to support early detection | **DSO1**: build an ANN that finds at least 95% of the cancers | Reached: recall of 95.2% on the test, 97.0% in cross-validation |
| **BO2**: make fewer classification mistakes | **DSO2**: select the variables, compare four models, tune the ANN | Partly reached: 18 variables instead of 30 and fewer missed cancers, but more false alarms |
| **BO3**: help doctors see high-risk patients first | **DSO3**: test on external datasets, explain each score, suggest a next step | Reached, as a prototype |

## Main results

First ANN (30 inputs, one hidden layer of 16 neurons) on WDBC:

| | Accuracy | Recall | Precision | F1 | AUC |
|---|---|---|---|---|---|
| Test set (114 patients) | 98.25% | 95.24% | 100% | 0.976 | 0.997 |
| Cross-validation (30 folds) | 97.42% | 97.00% | 96.27% | 0.966 | 0.995 |

Tuned ANN on the three test sets, with the chosen decision threshold:

| Dataset | Threshold | Missed cancers | False alarms | Accuracy | Recall | Precision |
|---|---|---|---|---|---|---|
| WDBC | 0.20 | 2 of 42 | 3 | 95.6% | 95.2% | 93.0% |
| Wisconsin Original | 0.15 | 0 of 48 | 3 | 97.8% | 100% | 94.1% |
| Mammographic Mass | 0.25 | 3 of 89 | 50 | 72.5% | 96.6% | 63.2% |

The method works well on cell measurements and is weaker on mammograms, which have only four inputs.

## Datasets

All three are public (UCI Machine Learning Repository).

| Dataset | Rows used | Inputs | Content |
|---|---|---|---|
| [Wisconsin Diagnostic (WDBC)](https://doi.org/10.24432/C5DW2B) | 569 | 30 | Cell nuclei measured by a computer. Included in scikit-learn |
| [Wisconsin Original](https://doi.org/10.24432/C5HP4Z) | 691 | 9 | Cell scores from 1 to 10 given by a doctor |
| [Mammographic Mass](https://doi.org/10.24432/C53K6Z) | 961 | 4 | Age, shape, margin and density of the mass |

## Installation

You need **Python 3.12** and [Git](https://git-scm.com/downloads).

```bash
git clone https://github.com/eyaromdhani/MLA_Project.git
cd MLA_Project
python -m pip install -r app/requirements.txt
python -m pip install notebook seaborn
```

The last line is only needed for the notebook.

## How to run

**The notebook** (complete study)

```bash
python -m notebook MLA_breast_cancer_ANN_part1-2.ipynb
```

Then choose **Run > Run All Cells**. The 81 runs of the grid search are read from `results/grid_search.csv`; delete this file to compute them again.

**The RoseCare application**

```bash
python -m streamlit run app/app.py
```

Then open http://localhost:8501. It shows the risk groups, the explained score of each patient, the results and the pipeline.

**The automated pipeline** (load, check and fix, train, evaluate, save)

```bash
python app/pipeline.py "WDBC"
```

The other names are `"Wisconsin Original"` and `"Mammographic Mass"`.

**The history of the runs** (after at least one run)

```bash
python -m mlflow ui --backend-store-uri sqlite:///mlflow.db
```

Then open http://localhost:5000.

### Assistant (optional)

Rosa, the assistant of the application, needs a free [Gemini key](https://aistudio.google.com/apikey). Paste it in the **Assistant** page. To keep it, copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and put your key there. **Never commit this file.** The messages are sent to Google, so never type the data of a real patient.

## Project structure

```
MLA_breast_cancer_ANN_part1-2.ipynb   Complete study (final version)
First_version.ipynb                   First version, kept for history
app/                                  RoseCare application and pipeline
data/external/                        The two external datasets
results/                              Grid search and architecture figure
report/                               Report (PDF) and its figures
GUIDE_INSTALLATION.md                 Installation guide in French
```

## Method in short

1. **Understand the data**: quality, scale, outliers, correlations.
2. **DSO1**: standardize the data, train the ANN, check it with cross-validation and two reference models.
3. **DSO2**: five versions of the data, variable selection (RFECV), comparison with logistic regression, SVM and random forest, Taguchi L9 tuning (9 runs instead of 81), choice of the threshold with the F2-score.
4. **DSO3**: external datasets, risk groups, explanations (permutation importance and SHAP), next step based on BI-RADS.
5. **Automation**: Prefect runs the steps, MLflow keeps the history.

## Tools

Python, scikit-learn, pandas, NumPy, SciPy, Matplotlib, seaborn, SHAP, Prefect, MLflow, Streamlit. The exact versions are in [app/requirements.txt](app/requirements.txt).

## Limits

- The test sets are small: on WDBC, one missed cancer changes the recall by 2.4 points.
- The test sets were used to check several models, so the final results can be slightly optimistic.
- The models were not tested in another hospital or with doctors.
- With other library versions, a few rows of Wisconsin Original can change side in the split, so its scores can move slightly.

## Team NeuroX (class DAS_I16)

Eya Allah Romdhani, Oumaima Zaghouani, Mohamed Aziz Bouslama, Rayen Samoud, Mohamed Hedi Mehdoui, Fedi Mouelhi

Teacher: Wiem Trabelsi

## Reference

Rahman, M. A., Muniyandi, R. C., Albashish, D., Rahman, M. M., & Usman, O. L. (2021). Artificial neural network with Taguchi method for robust classification model to improve classification accuracy of breast cancer. *PeerJ Computer Science*, 7, e344. https://doi.org/10.7717/peerj-cs.344

The other references are in the report.
