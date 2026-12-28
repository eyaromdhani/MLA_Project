"""Builds report.html, then Breast_Cancer_ANN_Report.pdf with Microsoft Edge.
Change the cover information here, then run:  python build_report.py"""
import subprocess
import tempfile
from pathlib import Path

COVER = {
    "Group": "NeuroX",
    "Members": "Eya Allah Romdhani<br>Oumaima Zaghouani<br>Mohamed Aziz Bouslama<br>Rayen Samoud<br>Mohamed Hedi Mehdoui<br>Fedi Mouelhi",
    "Class": "DAS_I16",
    "Teacher": "Wiem Trabelsi",
    "Date": "28 December 2026",
}
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
HERE = Path(__file__).resolve().parent
pages = []


def table(head, rows, right=(), hl=(), cls=""):
    """hl: numbers of the highlighted rows; right: numbers of the columns aligned on the right."""
    al = lambda i: ' class="r"' if i in right else ""
    h = "".join(f"<th{al(i)}>{c}</th>" for i, c in enumerate(head))
    b = "".join(f"<tr{' class=hl' if k in hl else ''}>" + "".join(f"<td{al(i)}>{c}</td>" for i, c in enumerate(r)) + "</tr>"
                for k, r in enumerate(rows))
    return f'<table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'


def fig(name, caption, width="100%"):
    return f'<figure><img src="img/{name}.png" style="width:{width}" alt=""><figcaption>{caption}</figcaption></figure>'


def box(title, text):
    return f'<div class="box"><b>{title}</b><p>{text}</p></div>'


def ref(key):
    return f'<a class="pg" href="#{key}" data-ref="{key}">?</a>'


def page(key, number, title, body, sub="", toc=None):
    """toc: name shown in the contents (None = not shown)."""
    h = f'<h1><span>{number}</span>{title}</h1>' if title else ""
    s = f"<h2>{sub}</h2>" if sub else ""
    t = f' data-toc="{toc}"' if toc else ""
    pages.append(f'<section class="page" id="{key}"{t}><header><b>ESPRIT / MACHINE LEARNING</b><b>PROJECT REPORT</b></header>'
                 f'<main>{h}{s}{body}</main><footer><span>Breast mass classification with neural networks</span><b class="num"></b></footer></section>')


LEAD = lambda t: f'<p class="lead">{t}</p>'

# ------------------------------------------------------------------ cover, summary, contents, key words
info = "".join(f"<tr><td>{k}</td><td>{v}</td></tr>" for k, v in COVER.items() if v)
pages.append(f'''<section class="page cover" id="cover"><div class="band"></div><main>
<p class="kicker">ESPRIT / MACHINE LEARNING PROJECT REPORT</p>
<p class="big">Breast Mass Classification<br>with Neural Networks</p>
<p class="sub">Can a computer use measurements from a breast mass to tell whether it is cancerous, and explain why?</p>
<div class="kpis"><div><b>40 of 42</b>cancers found in the main test</div><div><b>98.25%</b>correct answers</div><div><b>3</b>public datasets</div></div>
<table class="info">{info}</table>
<p class="small">Reference article: Rahman et al. (2021), <i>PeerJ Computer Science</i>, 7, e344.<br>Student project. It is not a medical device.</p></main></section>''')

flow = '<div class="flow">' + "<i>→</i>".join(f"<div><b>{a}</b><span>{b}</span></div>" for a, b in [
    ("1. Data", "Measurements of a breast mass"), ("2. Neural network", "Learns from known cases"), ("3. Risk score", "From 0% to 100%"),
    ("4. Explanation", "What raised or lowered the score"), ("5. Doctor", "Reviews and decides")]) + "</div>"
page("summary", "", "Summary", LEAD("The whole project in one page.") + f'''
<h3>The problem</h3><p>A breast mass can be <b>benign</b> (not cancer) or <b>malignant</b> (cancer). Missing a cancer delays the treatment.
We wanted to know if a computer program can help doctors to tell the two apart.</p>
<h3>What we did</h3><p>We trained an <b>artificial neural network (ANN)</b>, a program that learns from examples. We used 569 cases with a known diagnosis: 455 to learn and 114 to test.
We then improved it, tested the same method on two other datasets, and gave each patient an explained risk score.</p>
<h3>The path of a patient's data</h3>{flow}
<h3>What we found</h3>''' + table(["Objective", "Main result", "Reached?"], [
    ["<b>DSO1</b> / Find at least 95% of the cancers", "40 of 42 cancers found (95.2%), 98.25% of correct answers, AUC 0.997", "Yes"],
    ["<b>DSO2</b> / Reduce the mistakes", "18 measurements instead of 30 with the same test result; 9 tuning trials instead of 81; fewer missed cancers on mammograms, but more false alarms", "Partly"],
    ["<b>DSO3</b> / Other data and explanations", "Recall of 95.2%, 100% and 96.6% on three test sets; each score is explained", "Yes, as a prototype"]]) +
    box("THE MESSAGE TO REMEMBER", "The network is accurate on cell measurements and weaker on mammograms. It was not clearly better than simpler methods. "
        "It can support a doctor, but it cannot replace one."))

page("contents", "", "Contents", '<div id="toc"></div>' + box("NEW TO MACHINE LEARNING?", f"Read the summary, then the key words on page {ref('words')}. "
     "Every technical word is explained there in one sentence. The green boxes give the idea of a page in a few words."))

words = [("The project", [("BO / DSO", "Business objective (what is useful for doctors) / data science objective (what we measure)."),
    ("Benign / malignant", "Not cancer / cancer."), ("BI-RADS", "Scale used by radiologists to say how suspicious a mammogram is."),
    ("Pipeline", "Steps that the computer always runs in the same order.")]),
  ("The model", [("Model", "A program that has learned from examples and makes predictions."), ("Neural network (ANN)", "A model made of small connected calculations."),
    ("Neuron", "One small calculation: it combines several numbers into one."), ("Hidden layer", "The group of neurons between the measurements and the final score."),
    ("ReLU, logistic, tanh", "Three rules (activations) a neuron can use to transform its result."),
    ("L2 penalty (alpha)", "A brake that stops the network from giving too much weight to one input."),
    ("Learning rate", "The size of each correction made while learning."), ("Hyperparameter", "A setting chosen by us before the training, such as the number of neurons.")]),
  ("The tests", [("Training / test records", "Cases used to learn / cases kept aside to check the result."), ("Cross-validation", "Testing several times, each time on a different part of the records."),
    ("Grid search", "Trying every combination of settings."), ("Taguchi method", "Trying a small, balanced set of combinations instead of all of them."),
    ("S/N ratio", "Taguchi score: high when the results are good and stable."), ("PCA", "Mixing many measurements into a few summary numbers."),
    ("RFECV", "Removing the weakest measurements one at a time and checking the result.")]),
  ("The results", [("Confusion matrix", "Table that counts correct answers and both kinds of mistakes."), ("Accuracy", "Share of all answers that are correct."),
    ("Recall", "Share of the cancers that the program finds."), ("Precision", "Share of the alerts that really are cancers."),
    ("F1 and F2", "Scores from 0 to 1 that combine recall and precision. F2 gives more weight to recall."),
    ("ROC curve and AUC", "How well cancers are ranked above benign cases: 1 is perfect, 0.5 is chance."),
    ("Threshold (cut-off)", "The score at which the program raises an alert."), ("SHAP", "Method that shows what raised or lowered one score.")])]
page("words", "", "Key words", LEAD("All the technical words of this report, in one sentence each.") + '<table class="gloss">' + "".join(
    f'<tr class="g"><td colspan="2">{g}</td></tr>' + "".join(f"<tr><td><b>{a}</b></td><td>{b}</td></tr>" for a, b in w) for g, w in words) + "</table>", toc="Key words")

# ------------------------------------------------------------------ 1 introduction
page("intro", "1", "Introduction", LEAD("Finding breast cancer early saves lives. We studied how a neural network can support this work.") + '''
<h3>Context and motivation</h3><p>Breast cancer is a major cause of death among women, and finding it early greatly improves the outcome.
Doctors examine a mass with images or with a few cells taken by a thin needle. This work is difficult, and mistakes are possible.
A computer tool can offer a second opinion.</p>
<h3>The problem</h3><p>For each recorded case, we have measurements and the known diagnosis. The program must predict one of two answers: benign or malignant.
This is called <b>binary classification</b>. Two mistakes are possible, and they do not have the same cost:</p>''' + table(["Mistake", "Meaning", "Consequence"], [
    ["<b>Missed cancer</b> (false negative)", "A cancer is called benign", "The treatment is delayed: the most dangerous mistake"],
    ["<b>False alarm</b> (false positive)", "A benign mass is called malignant", "Extra exams and stress for the patient"]]) + '''
<h3>Business objectives (BO): what is useful for doctors</h3><ul><li><b>BO1</b> / Tell benign from malignant tumors to support early detection.</li>
<li><b>BO2</b> / Make fewer classification mistakes.</li><li><b>BO3</b> / Help doctors to see the high-risk patients first, with a suggested next step.</li></ul>
<h3>Data science objectives (DSO): what we built and measured</h3>''' + table(["Objective", "What we do", "Serves"], [
    ["<b>DSO1</b>", "Build an ANN that finds at least 95% of the cancers. We also aim for at least 95% of correct answers.", "BO1"],
    ["<b>DSO2</b>", "Select the measurements, compare models and tune the settings to reduce the wrong predictions.", "BO2"],
    ["<b>DSO3</b>", "Test the method on two other datasets, explain each risk score and suggest a next step for mammograms.", "BO3"]]), toc="Introduction")

# ------------------------------------------------------------------ 2 literature
page("lit", "2", "Literature Review", LEAD("Our reference article reports 98.80% accuracy. To understand this number, we first look at how it was obtained.") + '''
<h3>The reference article: Rahman and colleagues (2021) [1]</h3>
<p>The authors used the same dataset as us, <b>WDBC</b>, and a neural network with one hidden layer. Their question was: how many neurons should this layer have?</p>
<p>Too few neurons cannot learn the problem. Too many make the training longer and can learn details that are not useful.
Instead of guessing, they used the <b>Taguchi method</b>, which tests a small and balanced set of experiments.</p>
<ul><li>They tested from 10 to 20 neurons. <b>15 neurons</b> gave the best result.</li>
<li>They compared four ways to divide the data. The best one was <b>70% to learn, 15% to validate and 15% to test</b>.</li>
<li>They repeated the experiment 30 times. The average test accuracy was <b>98.80%</b>.</li></ul>
<h3>Same idea, different experiment</h3>''' + table(["", "Rahman and colleagues [1]", "Our project"], [
    ["Software", "MATLAB R2017b", "Python and scikit-learn"], ["Network", "1 hidden layer, 15 neurons", "1 hidden layer, 16 neurons at first, then tuned"],
    ["What Taguchi chooses", "The number of neurons and the data split", "Four settings: neurons, activation, L2 penalty, learning rate"],
    ["Data split", "70% / 15% / 15%", "80% / 20%, with cross-validation inside the 80%"], ["Main measure", "Accuracy", "Recall first, then accuracy, precision, F1 and AUC"],
    ["Datasets", "WDBC", "WDBC and two external datasets"], ["Explanation of each result", "Not included", "SHAP and a risk score"]]) +
    box("STRENGTH AND LIMIT OF THE ARTICLE", "It shows that a few planned experiments are enough to choose a good network. But it focuses on accuracy: "
        "this number does not say how many of the mistakes are missed cancers. This is the question we add."), sub="2.1 The reference article", toc="Literature review")

page("lit2", "2", "Literature Review", table(["Study", "Data", "Method", "Main result", "What we learn from it"], [
    ["Wolberg and Mangasarian (1990) [2]", "370 samples, nine cell scores from 1 to 10", "Separating planes", "369 of 370 samples correctly separated", "Nine simple scores already carry a strong signal"],
    ["Wolberg and colleagues (1994) [3]", "569 patients, plus 54 new ones", "Image analysis and machine learning", "97% estimated by cross-validation; 100% on the 54 new cases", "Use cross-validation, then new cases"],
    ["Elter and colleagues (2007) [4]", "Two mammography databases", "Decision tree, similar past cases, ANN", "AUC of 0.87, 0.89 and 0.88 on one database", "On mammograms the ANN is not always the best: compare several methods"],
    ["Agarap (2018) [5]", "WDBC, 70% / 30%", "Six algorithms", "About 99.04% test accuracy for a neural network", "All six methods were above 90%: WDBC is an easy dataset"],
    ["Rahman and colleagues (2021) [1]", "WDBC", "ANN and Taguchi", "98.80% average test accuracy", "Plan the experiments instead of trying everything"]], cls="tight") + '''
<h3>What these studies have in common</h3><p>On cell measurements, very different methods often reach about 97% or more. On mammograms, the results are lower, whatever the method.
<b>The type of data seems to matter more than the choice of the algorithm.</b> Our own results show the same thing.</p>
<h3>What is still missing, and what we add</h3><ul>
<li><b>Two kinds of mistakes.</b> We always count the missed cancers and the false alarms separately.</li>
<li><b>Several datasets.</b> We apply the same steps to three datasets instead of one.</li>
<li><b>An explanation.</b> A doctor cannot trust a number alone. We use <b>SHAP</b> [6], which gives to each measurement its share of the score.</li>
<li><b>A use in practice.</b> For mammograms, we connect the score to a published guide on BI-RADS [7]. We also built an application.</li></ul>''' +
    box("HOW TO READ THESE PERCENTAGES", "The studies did not use the same patients or the same way of testing. Their results show a tendency. They are not a ranking."),
    sub="2.2 Other studies, side by side")

# ------------------------------------------------------------------ 3 datasets
page("data", "3", "Dataset Description", LEAD("We used three public datasets. Each row is one recorded case, with measurements and the diagnosis.") + table(
    ["Dataset", "Records", "Benign", "Malignant", "Inputs", "To learn", "To test"], [["<b>Wisconsin Diagnostic (WDBC)</b> [8]", 569, 357, 212, 30, 455, 114],
    ["<b>Wisconsin Original</b> [9]", 691, 453, 238, 9, 552, 139], ["<b>Mammographic Mass</b> [10]", 961, 516, 445, 4, 768, 193]], right=range(1, 7)) + '''
<p class="note">Counts after cleaning. The measurements are different, so we trained one model per dataset and never merged the tables.</p>
<h3>WDBC: measurements of cell nuclei</h3><p>A thin needle takes cells from the mass. A computer then measures the <b>nucleus</b> (the center) of each cell on an image:
radius, texture, perimeter, area, smoothness, compactness, concavity, concave points, symmetry and fractal dimension. Each of these 10 measurements is given in three versions:
the <b>mean</b>, the <b>standard error</b> and the <b>"worst"</b> value (average of the three largest). This gives 30 inputs.</p>
<h3>Wisconsin Original: nine scores given by a doctor</h3><p>Each score goes from 1 (most normal) to 10 (most abnormal), for example the uniformity of the cell size.
Some rows share the same identifier. We always keep them on the same side, so that no identifier is in both the training and the test records.</p>
<h3>Mammographic Mass: description of an X-ray image</h3><p>The four inputs are the age and the shape, margin (edge) and density of the mass.
The file also contains the <b>BI-RADS</b> score of the radiologist. We do not give it to the model, because the model would only copy the doctor.</p>
<h3>Quality of the data</h3>''' + table(["Problem found", "Where", "What we did"], [
    ["Missing values", "16 in Wisconsin Original; 160 in the four mammogram inputs", "Filled with typical values of the training records"],
    ["Impossible values", "17 BI-RADS scores outside the 1 to 5 scale", "Replaced by \"missing\""], ["Exact copies", "8 in Wisconsin Original (same identifier)", "Removed"],
    ["Identical rows, no identifier", "272 in Mammographic Mass", "Kept: two patients can have the same description"],
    ["Extreme values", "171 of the 569 WDBC patients", "Kept: 54% of the malignant cases have one, against 16% of the benign cases"]]), toc="Dataset description")

page("data2", "3", "Dataset Description", '''<p>Before training a model, we looked at each measurement alone. Blue shows the benign cases and red the malignant ones.
<b>When the two curves are far apart, the measurement is useful.</b></p>''' + fig("c31", "Three of the most useful measurements (top), one in the middle and the two weakest (bottom right). WDBC, 569 patients.", "92%") + '''
<ul><li><b>Best clues:</b> the size of the nucleus and the dents in its edge. "Worst perimeter" alone has an AUC of 0.975. Cancer nuclei are often bigger and more irregular.</li>
<li><b>Weakest clues:</b> "texture error" (0.512) is close to tossing a coin.</li>
<li><b>One clue is not enough:</b> even for the best one, the curves overlap. This is why we combine the measurements.</li></ul>''' +
    fig("c75", "Share of cancers in the Mammographic Mass dataset. Shape: 4 = irregular. Margin: 1 = well defined, 5 = spiculated. Density changes little.", "92%") + '''
<p>On mammograms, the risk goes up with the age, an irregular shape and a badly defined edge. With only four inputs, we expect lower scores than on the cell datasets.</p>''',
    sub="3.1 Which measurements separate the two groups?")

page("data3", "3", "Dataset Description", fig("c36", "Measurements joined on the left side of the dashed line are strongly related. WDBC, 30 measurements.", "74%") + '''
<h3>How to read this figure</h3><p>Two measurements that join near zero carry almost the same information. For example, a nucleus with a large radius also has a long perimeter:
their correlation is 0.998, where 1 means a perfect link. The dashed line gives <b>11 groups</b>. The largest one contains nine measurements of size.</p>
<h3>What we decided</h3>''' + table(["What we saw", "What we decided"], [
    ["The averages are very different: about 880 for an area, 0.004 for the smallest one", "Put all the inputs on the same scale"],
    ["62.7% of the WDBC cases are benign", "Do not trust accuracy alone: a program that always says \"benign\" would already be right in 62.7% of the cases"],
    ["Many measurements repeat the same information", "Test a shorter list in DSO2"], ["The dataset is small", "Repeat the tests with cross-validation"]]), sub="3.2 Many measurements say the same thing")

# ------------------------------------------------------------------ 4 methodology
page("method", "4", "Methodology", LEAD("The network makes a prediction, compares it with the known diagnosis, and corrects itself.") + '''
<div class="net"><div><b>30</b>measurements<span>size, texture, shape</span></div><i>→</i><div class="d"><b>16</b>neurons<span>hidden layer</span></div><i>→</i><div><b>1</b>score<span>between 0 and 1</span></div></div>
<h3>How a neuron works</h3><p>A neuron gives a <b>weight</b> to each input, adds everything, then applies a simple rule. With <b>ReLU</b>, positive results are kept and negative results become zero.
The last neuron turns the result into a score between 0 and 1. A high score means that the case looks like the malignant examples.</p>
<h3>How the network learns</h3><ol><li>It gives a score to a training record.</li><li>It measures its error. A confident mistake costs more than a hesitant one.</li>
<li>It goes backwards to find which weights caused the error (<b>backpropagation</b>).</li><li>It corrects the weights with a method called <b>Adam</b> [11], and starts again until the error stops going down.</li></ol>
<h3>Why this network?</h3>''' + table(["Choice", "Reason"], [
    ["A neural network", "It is the subject of our project and the method of the reference article. It can also learn relations that a straight line cannot."],
    ["One hidden layer", "Same structure as the article. The dataset is small, so a deep network would have too much to learn."],
    ["16 neurons to start", "Close to the 15 neurons of the article. It is also the middle of the three sizes that we test in DSO2 (8, 16 and 32)."],
    ["ReLU and Adam", "Standard choices of scikit-learn. We test the other activations in DSO2."],
    ["Threshold of 0.50 to start", "The usual value. We adapt it in DSO2, because missing a cancer is worse than a false alarm."]]) +
    box("SCORE AND THRESHOLD ARE TWO DIFFERENT THINGS", "Imagine a score of 0.35. With a threshold of 0.50, there is no alert. With a threshold of 0.25, there is one. "
        "The patient and the score are the same: only our rule changed."), sub="4.1 How the neural network works", toc="Methodology")

L9 = [("8", "logistic", "0.0001", "0.001", "0.9667", "-0.3101"), ("8", "tanh", "0.01", "0.01", "0.9651", "-0.3189"), ("8", "ReLU", "1", "0.1", "0.9462", "-0.5124"),
      ("16", "logistic", "0.01", "0.1", "0.9665", "-0.3079"), ("16", "tanh", "1", "0.001", "0.9611", "-0.3611"), ("16", "ReLU", "0.0001", "0.01", "0.9714", "-0.2616"),
      ("32", "logistic", "1", "0.01", "0.9355", "-0.6182"), ("32", "tanh", "0.0001", "0.1", "0.9590", "-0.3814"), ("32", "ReLU", "0.01", "0.001", "0.9701", "-0.2781")]
page("taguchi", "4", "Methodology", LEAD("Testing every combination takes 81 trials. Taguchi chooses 9 that represent them well.") + '''
<h3>A simple comparison</h3><p>Imagine a cake recipe with four choices: the oven temperature, the time, the sugar and the flour. With three options for each one, there are
3 × 3 × 3 × 3 = <b>81 recipes</b>. Baking all of them is a <b>grid search</b>. Taguchi bakes only 9, chosen so that <b>each option appears three times</b>, with different partners.
We can then compare the options fairly.</p>
<h3>The four settings and their three levels</h3>''' + table(["Setting", "What it controls", "Level 1", "Level 2", "Level 3"], [
    ["<b>Neurons</b>", "How many small calculations work together", "8", "16", "32"], ["<b>Activation</b>", "How each neuron transforms its result", "logistic", "tanh", "ReLU"],
    ["<b>L2 penalty (alpha)</b>", "The brake on very large weights", "0.0001", "0.01", "1"], ["<b>Learning rate</b>", "The size of each correction", "0.001", "0.01", "0.1"]]) + '''
<h3>The method in five steps</h3><ol><li><b>Plan.</b> Take the ready-made table of 9 trials, called <b>L9</b>.</li>
<li><b>Test.</b> Train the network with each of the 9 combinations and measure F1 on 30 rounds of cross-validation.</li>
<li><b>Score.</b> Compute the <b>S/N ratio</b> (signal-to-noise) of each trial. It rewards results that are high <i>and</i> stable.</li>
<li><b>Combine.</b> For each setting, average the S/N of its three trials and keep the best level.</li>
<li><b>Confirm.</b> Test the final combination, because it may not be one of the 9 trials.</li></ol>
<div class="formula">S/N = −10 × log<sub>10</sub> ( average of 1 / F1² )<span>The closer to 0, the better. One bad round lowers the ratio a lot.</span></div>''' +
    box("DIFFERENCE WITH THE ARTICLE", "The article uses Taguchi to choose the number of neurons and the data split. We keep the same principle, but we use it on four settings of the network. "
        "We also compare the 9 trials with the full grid search of 81, to check if the shortcut is safe."), sub="4.2 The Taguchi method", toc="— The Taguchi method")

page("method3", "4", "Methodology", LEAD("Each objective answers a question, and prepares the next one.") + table(["Step", "Question", "Method", "Why this method"], [
    ["<b>DSO1</b>", "Is a simple ANN good enough?", "ANN with 16 neurons, compared with logistic regression and a program that always says \"benign\"", "A result has no meaning without a point of comparison"],
    ["<b>DSO2</b> / inputs", "Do we need all 30 measurements?", "Five ways to prepare the data, then RFECV", "RFECV removes the weakest input step by step and checks the effect"],
    ["<b>DSO2</b> / models", "Is another method better?", "ANN, logistic regression, SVM and random forest", "Four families of models that work in very different ways"],
    ["<b>DSO2</b> / settings", "Which settings are the best?", "Taguchi L9, checked with a grid search", "The method of the article, with a control"],
    ["<b>DSO2</b> / threshold", "When should we raise an alert?", "Best F2-score among 19 thresholds", "F2 gives more weight to the missed cancers"],
    ["<b>DSO3</b> / other data", "Does the method work elsewhere?", "Same steps on two external datasets", "Good results on one dataset prove little"],
    ["<b>DSO3</b> / explanation", "Why this score?", "Permutation importance and SHAP", "One explains the model in general, the other explains one patient"],
    ["<b>DSO3</b> / next step", "What could the doctor do next?", "BI-RADS guide and one review rule", "A published guide is safer than a rule invented by us"]], cls="tight") + '''
<h3>The four models that we compare</h3><ul><li><b>Neural network.</b> Combines the inputs in several stages.</li>
<li><b>Logistic regression.</b> Gives one weight to each input and adds them. Simple, and easy to explain.</li>
<li><b>Support vector machine (SVM).</b> Looks for the best border between the two groups. Our version allows a curved border.</li>
<li><b>Random forest.</b> 300 decision trees ask simple questions, then their answers are combined.</li></ul>
<h3>How we avoid cheating without knowing it</h3><p>If the model sees information from the test records, its result looks better than it is. This is called <b>data leakage</b>.
We compute the typical values and the common scale on the training records only. The settings and thresholds are also chosen without the test records.</p>''', sub="4.3 The plan of the project")

# ------------------------------------------------------------------ 5 implementation
page("impl", "5", "Implementation", LEAD("The whole study is in one Python notebook. Every model follows the same preparation steps.") + '''
<h3>Preparing the records</h3><ol><li><b>Same labels.</b> The three sources write the diagnosis differently. We use 1 for malignant and 0 for benign.</li>
<li><b>Fill the gaps.</b> A missing number is replaced by the median (the middle value) of the training records. A missing category is replaced by the most frequent one.</li>
<li><b>Same scale.</b> We measure how far each value is from the average. Large numbers, such as an area, no longer dominate the others.</li>
<li><b>Categories become yes/no questions.</b> For example: "Is the shape irregular?" The four mammogram inputs become 11 columns.</li></ol>
<h3>Tools and versions</h3>''' + table(["Tool", "Version", "Role in the project"], [["Python", "3.12", "Programming language"], ["pandas / NumPy", "3.1.2 / 2.5.3", "Organize the records and compute"],
    ["Matplotlib / seaborn", "3.11.2 / 0.13.2", "Draw the figures"], ["SciPy", "1.18.1", "Group the related measurements"], ["scikit-learn [11–13]", "1.10.0", "Prepare the data, train and test the models"],
    ["SHAP [6]", "0.54.1", "Explain the score of one patient"], ["Prefect [14]", "3.9.9", "Run the steps of the pipeline in order"], ["MLflow [15]", "3.19.0", "Keep the history of the runs"],
    ["Streamlit", "1.69.0", "Build the RoseCare application"]], cls="tight") + '''
<h3>Obtaining the same results again</h3><ul><li>All random choices start from the same number, 42.</li><li>The three datasets are public, and a copy of the two external files is in the project folder.</li>
<li>The 81 trials of the grid search are saved in <code>results/grid_search.csv</code>. Delete this file to compute them again.</li>
<li>With other versions of the libraries, a few records can change side in the Wisconsin Original split, so its scores can move slightly.</li></ul>''' +
    box("TWO SEPARATE EXPERIMENTS IN DSO2", "Section 4.1 of the notebook selects the measurements and compares the models. Section 4.2 goes back to all the measurements and tunes the network. "
        "This is why the starting scores are not exactly the same."), sub="5.1 From the raw data to the model", toc="Implementation")

page("pipe", "5", "Implementation", LEAD("A pipeline is like a production line: one command, always the same steps, in the same order.") + fig("c155", "Architecture of the automated pipeline (notebook, section 6.1).") + table(
    ["Step", "What happens"], [["<b>1. Load</b>", "Read the chosen dataset. If the loading fails, wait five seconds and try again, up to two more times."],
    ["<b>2. Check and fix</b>", "Count the missing values, the impossible values and the copies. Impossible values become \"missing\"."],
    ["<b>3. Train</b>", "Keep the test records aside. Train the tuned network on the others."], ["<b>4. Evaluate</b>", "Test with 10 groups and the chosen threshold. Count both kinds of mistakes."],
    ["<b>5. Save</b>", "Keep the settings, the data problems, the scores, the confusion matrix and the model."]]) + '''
<h3>Two tools, two jobs</h3><p><b>Prefect</b> is the conductor: it runs the steps in the right order and tries again after a loading problem.
<b>MLflow</b> is the logbook: it keeps a record of each run, so we can compare them later.</p>
<h3>What stays outside the pipeline?</h3><p>The settings and the thresholds are chosen before, in the notebook. The explanations and the final tests are also done separately, in section 5 of the notebook.</p>''' +
    box("WHY AUTOMATE?", "When steps are run by hand, it is easy to forget one or to change the order. The pipeline removes this risk and keeps a proof of each run."), sub="5.2 The automated pipeline", toc="— The automated pipeline")

page("app", "5", "Implementation", LEAD("RoseCare shows the results of the project to someone who does not read code.") + fig("app_dash", "Dashboard: risk groups, cancers found, false alarms, and the patients to see first.", "88%") +
    fig("app_patient", "Patient page: the score, its group, the reasons and the suggested next step.", "88%"), sub="5.3 The RoseCare application", toc="— The RoseCare application")

page("app2", "5", "Implementation", table(["Page", "What the user can do"], [["<b>Dashboard</b>", "Choose a dataset, see the risk groups and open the most urgent patients"],
    ["<b>Patient</b>", "Read the score and its reasons, or enter a new patient"], ["<b>Results</b>", "Move the threshold and see the missed cancers and the false alarms change"],
    ["<b>Pipeline</b>", "Run the automated pipeline and read its history"], ["<b>Assistant</b>", "Ask questions to Rosa, by text or by voice"]]) +
    fig("app_rosa", "Rosa explains the score of a patient. She can answer in English or in French (here, in French).", "82%") + '''
<h3>How the assistant works</h3><p>Rosa uses <b>Gemini</b>, a language model from Google. For each question, she receives the values of the patient, the real scores of the project and strict rules:</p>
<ul><li>she explains the score, but she never computes or changes it;</li><li>she answers only about breast cancer and this project;</li><li>she never gives a diagnosis.</li></ul>''' +
    box("LIMITS OF THE APPLICATION", "It is a demonstration, not a medical tool. Rosa can make mistakes, like any language model. Her messages are sent to Google, so the data of a real patient must never be typed."),
    sub="5.3 The RoseCare application (continued)")

# ------------------------------------------------------------------ 6 experiments
page("exp", "6", "Experiments", LEAD("A good test uses patients that the program has never seen.") + '''
<h3>One part to learn, one part to test</h3><div class="split"><div style="width:80%">455 records to learn</div><div style="width:20%">114 to test</div></div>
<p>For WDBC, both parts have about the same share of cancers (37%). This is a <b>stratified</b> split. We do the same for the two other datasets.</p>
<h3>Why one test is not enough</h3><p>One test group can be easier than another. In <b>cross-validation</b> [12], we cut the records into groups. The model learns on all the groups except one,
and is tested on the last one. Each group takes its turn. Repeating this gives an average, and shows how much the result changes.</p>
<div class="cv">''' + "".join("<div>" + f"<em>Round {i + 1}</em>" + "".join(f'<span class="{"t" if i == j else ""}">{"test" if i == j else ""}</span>' for j in range(5)) + "</div>" for i in range(3)) +
    '<div><em>...</em></div></div><p class="note">Example with five groups: the dark group is the one used for the test.</p>' + table(["Question", "Records", "How we checked"], [
    ["Is the first result stable?", "All 569 WDBC records", "10 groups, repeated 3 times (30 rounds)"], ["Which measurements and which model?", "Training records only", "5 groups, repeated twice (10 rounds)"],
    ["Which settings?", "Training records only", "10 groups, repeated 3 times (30 rounds)"], ["Which threshold?", "Training records only", "10 groups, once"],
    ["What is the final result?", "Test records", "Final test of the chosen models"]]) + '''
<h3>The measures we use</h3>''' + table(["Measure", "Question", "Calculation"], [["<b>Accuracy</b>", "How many answers are right?", "Right answers / all cases"],
    ["<b>Recall</b>", "How many cancers do we find?", "Cancers found / all cancers"], ["<b>Precision</b>", "Can we trust an alert?", "Cancers found / all alerts"],
    ["<b>F1</b>", "Is there a good balance?", "2 × precision × recall / (precision + recall)"], ["<b>AUC</b>", "Are the cancers ranked above the benign cases?", "Area under the ROC curve"]], cls="tight"),
    sub="How we tested", toc="Experiments")

# ------------------------------------------------------------------ 7 results
R = "Results and Discussion"
page("r1", "7", R, LEAD("DSO1 is reached: 112 correct answers out of 114, and 40 of the 42 cancers found.") + '<div class="two"><div>' + table(["Known diagnosis", "Predicted benign", "Predicted malignant"], [
    ["<b>Benign</b> (72)", "72", "0"], ["<b>Malignant</b> (42)", "<b class=bad>2</b>", "40"]], right=(1, 2), hl=(1,)) + '<p class="note">Confusion matrix. The two mistakes are missed cancers.</p>' + table(["Measure", "Calculation", "Result"], [
    ["Accuracy", "112 / 114", "98.25%"], ["Recall", "40 / 42", "95.24%"], ["Precision", "40 / 40", "100%"], ["F1", "", "0.9756"], ["<b>AUC</b>", "", "<b>0.997</b>"]], right=(1, 2), hl=(4,)) + "</div><div>" +
    fig("roc1", "ROC curve of the first ANN on the 114 test records.") + '''</div></div>
<h3>How to read the ROC curve</h3><p>We move the threshold from high to low. Each point shows the cancers found (vertical) and the false alarms (horizontal). A perfect model goes straight to the top-left corner.
Our curve is very close to it. An AUC of 0.997 means that, if we take one malignant and one benign case at random, the malignant one gets the higher score almost every time.</p>
<div class="two"><div>''' + fig("c45", "Learning curve: the error goes down quickly, then becomes flat.") + '''</div><div><h3>Did the network learn well?</h3><p>The error falls quickly during the first rounds, then only small corrections remain.
The training stopped by itself after <b>334 rounds</b>. There is no big jump, so the learning is stable.</p></div></div>''' +
    box("HOW CAN PRECISION BE 100% WITH TWO MISSED CANCERS?", "All 40 alerts were right. The two missed cancers never gave an alert, so they lower the recall, not the precision. "
        "With one more missed cancer, the recall would be 39 of 42, or 92.9%: below our target."), sub="7.1 First network (DSO1)", toc="Results and discussion")

page("r1b", "7", R, '<h3>Was it luck?</h3><p>We repeated the test 30 times on all 569 records.</p>' + table(["Method", "Accuracy", "Recall", "Precision", "F1", "AUC"], [
    ["Always says \"benign\"", "62.74%", "0.00%", "no alert", "0", "0.5000"], ["Logistic regression", "97.78%", "96.05%", "98.01%", "0.9695", "0.9947"], ["<b>Neural network</b>", "97.42%", "97.00%", "96.27%", "0.9656", "0.9952"]], right=range(1, 6), hl=(2,)) + '''
<ul><li>The network stays above 95% on average, for both the accuracy and the recall.</li><li>83% of the rounds reach 95% accuracy. The lowest recall of a round is 85.7%: some groups are harder.</li>
<li>The network finds slightly more cancers. Logistic regression, a much simpler method, makes slightly fewer mistakes in total. The difference is smaller than the normal variation between rounds (about 2 points).</li></ul>
<h3>Comparison with the reference article</h3>''' + table(["Result on WDBC", "Accuracy", "How it was measured"], [["Rahman and colleagues [1]", "98.80%", "Average of 30 tests, 15% of the records each time"],
    ["Our ANN, single test", "98.25%", "One test on 114 records"], ["Our ANN, cross-validation", "97.42%", "Average of 30 rounds"], ["Agarap [5], neural network", "about 99.04%", "One split, 30% of the records"]], right=(1,), hl=(1, 2)) + '''
<p>Our results are a little below the article: 0.55 points on the single test, and 1.38 points in cross-validation. Here is how we explain it:</p>
<ul><li><b>Different test records.</b> In our test, one patient is worth 0.9 points. Our 0.55-point gap is less than one patient.</li>
<li><b>Different settings.</b> The software, the number of neurons and the data split are not the same.</li>
<li><b>Different goals.</b> The article looks for the best accuracy. We also want few missed cancers.</li></ul>''' +
    box("OUR HONEST ANSWER", "We did not beat the article, and we cannot say that its network is better than ours: the two were not tested on the same patients. "
        "The most reliable estimate of our accuracy is 97.4%, not 98.25%."), sub="7.2 Is the result stable, and how does it compare with the article?", toc="— Comparison with the article")

page("r2", "7", R, LEAD("The network keeps the same test result with 18 measurements instead of 30.") + '''
<h3>What we tried</h3><p>We kept the same network and changed only what it receives.</p>''' + table(["What the network receives", "Inputs", "F1", "Recall"], [["All the measurements, same scale", 30, "0.9705", "97.06%"], ["Large values reduced with a logarithm", 30, "0.9636", "96.76%"],
    ["All the measurements and 10 ratios", 40, "0.9659", "96.18%"], ["One measurement per related group", 10, "0.9501", "93.53%"], ["PCA (summary numbers)", 10, "0.9584", "95.29%"], ["<b>List chosen by RFECV</b>", "<b>18</b>", "<b>0.9713</b>", "<b>95.59%</b>"]], right=(1, 2, 3), hl=(5,)) +
    '<p class="note">Averages of 10 rounds on the training records.</p>' + fig("c84", "The first five versions (Raw = all the measurements, Reduced = one per group). The black lines show how much the score changes between rounds: they overlap.", "66%") + '''
<h3>Why we chose 18 measurements</h3><p>The F1 is almost the same as with all 30 (0.0008 more), and the recall is 1.47 points lower, but still above 95%.
The list is shorter by 40% and keeps real measurements, which are easier to explain than the mixed numbers of PCA. The 18 names are on page ''' + ref("appx") + '''.</p>
<h3>On the two other datasets</h3><ul><li><b>Wisconsin Original:</b> we keep the nine scores. With only two, the recall falls from 96.6% to 90.6%.</li>
<li><b>Mammographic Mass:</b> three columns are enough: the age, "irregular shape" and "well-defined edge".</li></ul>''' +
    box("LIMIT", "The list of 18 was chosen with all the training records before the comparison, so its average can be a little optimistic. On the test, it gives exactly the same result as before: 40 of 42 cancers, no false alarm."),
    sub="7.3 Fewer measurements (DSO2)", toc="— Selecting measurements and models")

page("r3", "7", R, LEAD("No method wins everywhere, and the differences are small.") + table(["Average F1 on the training records", "WDBC", "Wisconsin Original", "Mammographic Mass"], [["Neural network", "<b class=ok>0.9713</b>", "<b class=ok>0.9468</b>", "0.7846"],
    ["Logistic regression", "0.9655", "0.9389", "0.7888"], ["SVM", "0.9609", "0.9433", "<b class=ok>0.7938</b>"], ["Random forest", "0.9510", "0.9453", "0.7408"]], right=(1, 2, 3)) + '''
<p class="note">Best score of each column in green. All the models are tested on the same groups.</p>
<h3>What the table says</h3><ul><li>The network is first on the two cell datasets, but its lead is small: 0.0058 on WDBC and 0.0015 on Wisconsin Original.</li>
<li>On mammograms, the SVM is first and the network is third.</li><li>These gaps are smaller than the variation between rounds (0.02 to 0.03). Only the random forest is clearly behind, on mammograms.</li></ul>
<h3>The best model of each dataset on the test records</h3>''' + table(["Dataset", "Model", "Cancers found", "Missed", "False alarms", "Accuracy", "Recall", "F1"], [["WDBC", "ANN", "40 of 42", 2, 0, "98.25%", "95.24%", "0.9756"],
    ["Wisconsin Original", "ANN", "48 of 48", 0, 2, "98.56%", "100%", "0.9796"], ["Mammographic Mass", "SVM", "78 of 89", 11, 28, "79.79%", "87.64%", "0.8000"]], right=range(2, 8)) + '''
<h3>Why are mammograms harder?</h3><p>The cell datasets describe the cells directly, with 9 or 30 values. The mammogram dataset has only four simple descriptions, and one of them (density) is almost useless.
All four models have the same difficulty. <b>The limit seems to come from the information available, not from the choice of the model.</b></p>
<h3>Our decision</h3><p>We keep the neural network for the next steps. It is the subject of the project, and it is the best or close to the best on each dataset. We do not claim that it is better than the others.</p>''' +
    box("WHAT WE LEARNED", "A more complex model is not always a better model. On an easy dataset such as WDBC, a simple method already does very well."), sub="7.4 Comparing four models (DSO2)")

page("r4", "7", R, LEAD("Nine trials are enough to see which settings help the network.") + "<h3>The nine trials on WDBC</h3>" + table(["Trial", "Neurons", "Activation", "L2 penalty", "Learning rate", "Mean F1", "S/N"],
    [[i + 1, *r[:5], r[5].replace("-", "−")] for i, r in enumerate(L9)], right=(1, 3, 4, 5, 6), hl=(5,), cls="tight") + '''
<p class="note">Highlighted: the best of the nine trials. Each line is the average of 30 rounds on the training records.</p>
<h3>The effect of each setting</h3>''' + fig("c115", "Average S/N of each level. The red point is the best level, and \"delta\" is the distance between the best and the worst. In the figure: hidden_layer_sizes = neurons, alpha = L2 penalty.", "82%") + '''
<ul><li><b>Learning rate:</b> 0.001 is the best everywhere. The network learns better with small corrections.</li>
<li><b>L2 penalty:</b> it has the strongest effect on WDBC. A value of 1 is bad there, but good on the two other datasets.</li>
<li><b>Neurons:</b> 16 is the best on WDBC, close to the 15 of the article. 8 are enough for the two datasets with fewer inputs.</li></ul>''', sub="7.5 Taguchi: the nine trials (DSO2)", toc="— Taguchi tuning")

page("r4b", "7", R, "<h3>The settings that Taguchi recommends</h3>" + table(["Dataset", "Neurons", "Activation", "L2 penalty", "Learning rate"], [["WDBC", 16, "ReLU", "0.01", "0.001"], ["Wisconsin Original", 8, "ReLU", "1", "0.001"], ["Mammographic Mass", 8, "logistic", "1", "0.001"]], right=(1, 3, 4)) + '''
<h3>Confirmation: is the shortcut safe?</h3>''' + table(["Average F1 (30 rounds)", "First ANN", "Taguchi (9 trials)", "Grid search (81 trials)", "Rank of Taguchi"], [["WDBC", "0.9677", "0.9675", "0.9732", "16th of 81"],
    ["Wisconsin Original", "0.9480", "<b>0.9538</b>", "0.9538", "1st of 81"], ["Mammographic Mass", "0.7788", "<b>0.7891</b>", "0.7919", "16th of 81"]], right=range(1, 5)) + '''
<ul><li><b>Taguchi is efficient.</b> With nine times fewer trials, it stays within 0.006 of the best result.</li>
<li><b>The gain is small.</b> Nothing on WDBC, +0.006 on Wisconsin Original and +0.010 on mammograms. This is less than the variation between rounds (0.03 to 0.04).</li>
<li><b>The best trial is not always the final choice.</b> On WDBC, trial 6 has a slightly better F1 (0.9714) than the recommended combination (0.9675). Taguchi assumes that each setting acts alone. In reality, the settings influence each other.</li></ul>''' +
    box("WHAT WE CONCLUDE", "Taguchi saves a lot of time, and it confirms that our first network was already well set. It does not create a much better network. We keep its settings for the next steps."),
    sub="7.6 Taguchi against the full grid search (DSO2)")

bars = lambda v, m, c: f'<div class="bar"><span style="width:{v / m * 100:.0f}%;background:{c}"></span><b>{v}</b></div>'
page("r5", "7", R, LEAD("Lowering the threshold finds more cancers, but gives more false alarms.") + '''
<h3>How we chose the threshold</h3><p>We tried 19 thresholds from 0.05 to 0.95 [13] and kept the best <b>F2-score</b>, which gives more weight to the cancers.
Each score comes from a network that did not see the patient during its training.</p>
<h3>Mammographic Mass, 768 training records</h3><div class="two"><div class="bars"><p><b>Missed cancers</b></p>''' + f'''<label>0.50</label>{bars(64, 174, "#00695f")}<label>0.25</label>{bars(28, 174, "#00695f")}</div>
<div class="bars"><p><b>False alarms</b></p><label>0.50</label>{bars(90, 174, "#a5402d")}<label>0.25</label>{bars(174, 174, "#a5402d")}</div></div>
<p class="note">Same scale on both sides. The network finds 36 more cancers and raises 84 more false alarms.</p>''' + table(["Training records", "Threshold", "Missed cancers", "False alarms", "Recall", "Precision"], [["WDBC", "0.50 → 0.20", "6 → 3", "7 → 11", "96.5% → 98.2%", "95.9% → 93.8%"],
    ["Wisconsin Original", "0.50 → 0.15", "6 → 1", "12 → 19", "96.8% → 99.5%", "93.9% → 90.9%"], ["Mammographic Mass", "0.50 → 0.25", "64 → 28", "90 → 174", "82.0% → 92.1%", "76.4% → 65.3%"]], right=range(1, 6)) + '''
<h3>Is it a good exchange?</h3><p>The total number of mistakes goes up on the three datasets: from 13 to 14, from 18 to 20, and from 154 to 202. If all mistakes had the same cost, we would keep 0.50.
But a false alarm leads to another exam, while a missed cancer can cost a life. For a first check, we accept this exchange. The right balance must be decided with doctors.</p>''' +
    box("A SMOKE DETECTOR", "A very sensitive detector sometimes rings for toast, but it does not miss a fire. A less sensitive one is quieter, but more dangerous. Choosing the threshold means choosing between these two."),
    sub="7.7 Choosing the alert threshold (DSO2)", toc="— Alert threshold")

page("r6", "7", R, LEAD("The method works as well on other cell measurements. It is weaker on mammograms.") + '''<p>We trained the same 16-neuron network and a logistic regression on each complete dataset, with 30 rounds of cross-validation.</p>''' + table(["Dataset", "Model", "Accuracy", "Recall", "Precision", "F1", "AUC"], [
    ["WDBC", "Neural network", "97.42%", "97.00%", "96.27%", "0.9656", "0.9952"], ["", "Logistic regression", "97.78%", "96.05%", "98.01%", "0.9695", "0.9947"],
    ["Wisconsin Original", "Neural network", "96.82%", "97.05%", "94.19%", "0.9548", "0.9939"], ["", "Logistic regression", "96.43%", "94.66%", "95.24%", "0.9482", "0.9956"],
    ["Mammographic Mass", "Neural network", "79.25%", "80.72%", "76.17%", "0.7822", "0.8620"], ["", "Logistic regression", "79.91%", "81.25%", "76.93%", "0.7890", "0.8661"]], right=range(2, 7), hl=(0, 2, 4)) + '''
<p>On both cell datasets, the network finds about 97% of the cancers. On mammograms, it finds about 81%. This agrees with the study of Elter and colleagues [4], where the AUC was between 0.87 and 0.89 on other mammograms.</p>
<h3>Can we trust the percentage itself?</h3><div class="two"><div>''' + fig("c129", "Calibration curves of the tuned networks (training records).") + '''</div><div><p>If 100 patients have a risk close to 30%, about 30 of them should have cancer. Checking this is called <b>calibration</b>.
A perfect model follows the dashed line.</p><ul><li><b>Mammograms:</b> the green curve stays close to the line.</li><li><b>Cell datasets:</b> reliable near 0% and 100%. In the middle there are few patients, so we must be careful.</li></ul>''' + table(["Error (Brier score)", "Before", "After"], [["WDBC", "0.0182", "0.0238"], ["Wisconsin Orig.", "0.0273", "0.0284"], ["Mammographic", "0.1509", "0.1486"]], right=(1, 2), cls="tight") +
    '''<p class="note">Lower is better. A correction ("after") did not help on the cell datasets and changed little on mammograms. We kept the original scores.</p></div></div>''', sub="7.8 Other datasets (DSO3)", toc="— External datasets")

page("r7", "7", R, LEAD("On new mammograms, the lower threshold finds seven more cancers.") + table(["Test records", "Threshold", "Missed", "False alarms", "Accuracy", "Recall", "Precision", "F1", "AUC"], [
    ["WDBC", "0.50", 2, 0, "98.2%", "95.2%", "100%", "0.976", "0.997"], ["", "<b>0.20</b>", 2, 3, "95.6%", "95.2%", "93.0%", "0.941", ""], ["Wisconsin Original", "0.50", 0, 2, "98.6%", "100%", "96.0%", "0.980", "1.000"], ["", "<b>0.15</b>", 0, 3, "97.8%", "100%", "94.1%", "0.970", ""],
    ["Mammographic Mass", "0.50", 10, 23, "82.9%", "88.8%", "77.5%", "0.827", "0.889"], ["", "<b>0.25</b>", 3, 50, "72.5%", "96.6%", "63.2%", "0.764", ""]], right=range(1, 9), hl=(1, 3, 5), cls="tight") + '''
<p class="note">Tuned networks. Highlighted: the thresholds chosen on the training records. The AUC does not depend on the threshold.</p><div class="two"><div>''' + fig("roc3", "ROC curves on the test records. The dots show the chosen thresholds.") + '''</div><div><h3>Reading the results</h3><ul>
<li><b>Mammograms:</b> the network finds 86 of the 89 cancers instead of 79. The price is 27 more false alarms: 50 of the 104 benign cases now give an alert.</li>
<li><b>WDBC:</b> the lower threshold does not find the two missed cancers. Their scores stay below 20%.</li><li><b>Wisconsin Original:</b> no missed cancer with either threshold.</li></ul>
<p>Lowering the threshold helps when the model hesitates. It changes little when the model is already sure.</p></div></div>
<h3>Three risk groups</h3><p>Low is below 10%, medium is from 10% to 50%, and high is above 50%. These limits are our choice, not a medical standard.</p>''' + table(["Cancers / patients (test records)", "Low", "Medium", "High"], [["WDBC", "1 of 68", "1 of 6", "40 of 40"], ["Wisconsin Original", "0 of 85", "0 of 4", "48 of 50"], ["Mammographic Mass", "0 of 7", "10 of 84", "79 of 102"]], right=(1, 2, 3)) +
    box("BE CAREFUL", "One cancer is in a \"low\" group: low does not mean zero. Also, these test records were already used to check other models, and one test is small. An AUC of 1.000 on 139 records does not mean that the model is perfect."),
    sub="7.9 Final test (DSO3)", toc="— Final test")

page("r8", "7", R, LEAD("A score is more useful when we know where it comes from.") + '''
<h3>In general: which measurements matter the most?</h3><p>We mix the values of one column and look at the result. If the network becomes worse, this column was important.</p>''' + fig("c135", "Loss of AUC when one column is mixed. The three scales are different.") + '''
<ul><li><b>Mammographic Mass:</b> the margin, the shape and the age matter the most. Density is almost useless.</li><li><b>Wisconsin Original:</b> bare nuclei and clump thickness come first.</li>
<li><b>WDBC:</b> no measurement stands out. Many are almost copies: when one is mixed, the others replace it.</li></ul>
<h3>For one patient: why this score?</h3><p><b>SHAP</b> [6] divides the score between the measurements. A <b class="bad">red</b> bar raised the score, and a <b class="blue">blue</b> bar lowered it. A longer bar means a stronger effect.</p>''' + fig("c138", "Three WDBC patients: a cancer found, a cancer missed, and an uncertain benign case.") + '''
<ul><li><b>Cancer found (100%):</b> several measurements of size push the score up.</li><li><b>Cancer missed (0%):</b> this tumor looks benign on all its main measurements. No threshold can find it.</li>
<li><b>Uncertain case (51%, benign):</b> the texture raises the score, the symmetry and the smoothness lower it.</li></ul>''' +
    box("WHAT SHAP DOES NOT SAY", "SHAP explains the decision of the model. It does not give the medical cause of the cancer, and it does not prove that the prediction is right."), sub="7.10 Explaining the scores (DSO3)", toc="— Explaining the scores")

page("r9", "7", R, LEAD("For mammograms, the prototype combines the opinion of the radiologist and the score of the network.") + '''
<h3>The rule</h3>''' + table(["BI-RADS given by the radiologist", "Suggested next step"], [["1 or 2", "Routine screening"], ["3", "Follow-up in about 6 months"], ["4 or 5", "Biopsy (taking a small piece of tissue)"], ["Missing", "Ask the radiologist"], ["<b>3 or less, but the network gives more than 50%</b>", "<b>Review by a doctor (disagreement)</b>"]], hl=(4,)) + '''
<p>The first three lines come from a published guide [7]. We added the last two: a missing score goes back to the radiologist, and a disagreement goes to a doctor. <b>A low score never cancels a biopsy.</b></p>
<h3>Example of a patient card</h3><div class="card"><div><b>66%</b>high risk</div><table><tr><td>Shape</td><td>irregular</td><td>more risk</td></tr><tr><td>Margin</td><td>obscured (partly hidden)</td><td>more risk</td></tr><tr><td>Age</td><td>53 years</td><td>more risk</td></tr></table><div>BI-RADS 3<br><b>→ Review by a doctor</b></div></div>
<h3>What the prototype suggested</h3>''' + table(["Suggested next step", "Training cases", "Cancers", "Test cases", "Cancers"], [["Biopsy", 708, 338, 184, 87], ["Ask the radiologist", 18, 12, 1, 1], ["Review by a doctor (disagreement)", 13, 2, 2, 1], ["Follow-up in about 6 months", 19, 3, 5, 0], ["Routine screening", 10, 1, 1, 0], ["<b>Total</b>", "<b>768</b>", "<b>356</b>", "<b>193</b>", "<b>89</b>"]], right=range(1, 5)) + '''
<ul><li><b>Good point:</b> in the test, none of the 89 cancers was sent to routine screening or simple follow-up. In the training records, four were.</li>
<li><b>Weak point:</b> 184 of the 193 test patients are sent to biopsy, and 97 of them are benign. This safety comes mostly from the BI-RADS scores of the dataset, not from our network.</li>
<li><b>The review rule</b> selected 13 training patients, and 2 of them had cancer. It is a small safety net with many false alarms.</li></ul>''', sub="7.11 Suggested next step for mammograms (DSO3)", toc="— Suggested next step")

page("r10", "7", R, LEAD("The automated pipeline gives the same results as the notebook, and it repairs damaged data.") + "<h3>Same results, with one command</h3>" + table(["Training records", "Threshold", "Accuracy", "Recall", "Precision", "F1", "AUC"], [["WDBC", "0.20", "96.9%", "98.2%", "93.8%", "0.960", "0.995"], ["Wisconsin Original", "0.15", "96.4%", "99.5%", "90.9%", "0.950", "0.992"], ["Mammographic Mass", "0.25", "73.7%", "92.1%", "65.3%", "0.765", "0.860"]], right=range(1, 7)) + '''
<p>The recall and the precision are the same as on page ''' + ref("r5") + '''. The automation did not change the results. The pipeline also finds the real problems of the data: 16 missing values and 8 copies in Wisconsin Original,
and 162 missing and 17 impossible values in the mammogram file (BI-RADS included).</p>
<h3>Why damage the data on purpose?</h3><p>WDBC is perfectly clean, but real hospital data is not: a value is forgotten, a sensor sends an impossible number, a line is copied twice.
It is like a fire drill: we create the problem ourselves to check that the protection works. In a copy of WDBC, we removed 40 values, replaced 20 others by −999 and copied 10 rows.</p>''' + table(["WDBC", "Missing", "Impossible", "Copies", "Accuracy", "Recall", "Precision", "F1", "AUC"], [["Original", 0, 0, 0, "96.9%", "98.2%", "93.8%", "0.960", "0.995"], ["Damaged, then repaired", 40, 20, 10, "96.5%", "97.6%", "93.3%", "0.954", "0.995"]], right=range(1, 9), hl=(1,)) + '''
<ul><li>The pipeline found <b>all</b> the problems that we created.</li><li>The recall falls from 98.2% to 97.6%, which is one more missed cancer.</li>
<li>A typical value fills the gap, but it cannot give back the real measurement. Good data is still better than repaired data.</li></ul>''' +
    box("WHAT WE CAN FIND AGAIN LATER", "For each run, MLflow keeps the settings, the threshold, the data problems, the scores, the confusion matrix and the model."), sub="7.12 The automated pipeline", toc="— Pipeline results")

page("disc", "7", R, LEAD("What do all these results mean together?") + '''
<h3>1. The data matters more than the model</h3><p>In cross-validation, all the models have an F1 between 0.94 and 0.97 on cell measurements. On mammograms, none goes above 0.80. Changing the settings moved the F1 by about 0.01, and changing the model by 0.01 to 0.05.
Changing the type of data moved it by more than 0.15. To progress on mammograms, more information is needed, not a more complex network.</p>
<h3>2. Accuracy alone can hide the danger</h3><p>On the mammogram test, the lower threshold makes the accuracy fall from 82.9% to 72.5%. This looks like a worse model. But it misses 3 cancers instead of 10.
The best measure depends on what we want to avoid.</p>
<h3>3. Taguchi is a good shortcut, not a miracle</h3><p>Nine trials gave almost the same result as 81. This agrees with the idea of the article. But the first network was already good, so there was little to gain.</p>
<h3>4. An explanation shows the limits too</h3><p>SHAP helped us to understand one of our mistakes: a cancer whose measurements all look benign. No setting can correct this. Another exam is needed, and this is the role of the doctor.</p>
<h3>Did we reach our targets?</h3>''' + table(["Target", "Result", "Reached?"], [["Recall of at least 95% on WDBC (test)", "95.24%", "Yes, but with a small margin"], ["Recall of at least 95% on WDBC (cross-validation)", "97.00%", "Yes"], ["Accuracy of at least 95% on WDBC", "98.25% (test), 97.42% (cross-validation)", "Yes"],
    ["Fewer missed cancers <i>and</i> fewer false alarms", "Fewer missed cancers only", "Partly"], ["Recall of at least 95% on mammograms", "96.6% with the lower threshold, 88.8% without it", "Yes, with many false alarms"]]) +
    box("A NOTE ON THE MARGIN", "With only 42 cancers in the WDBC test, one patient changes the recall by 2.4 points. We reach the target, but one more missed cancer would have been enough to fail."), sub="7.13 Discussion", toc="— Discussion")

# ------------------------------------------------------------------ 8 conclusion
page("concl", "8", "Conclusion", LEAD("A small neural network can find most cancers from cell measurements and explain its answers. The decision must stay with the doctor.") + '''
<h3>Main findings</h3><ul><li><b>DSO1 / Reached.</b> On WDBC, the network gives 112 correct answers out of 114. It finds 40 of the 42 cancers, with an AUC of 0.997. This is close to the 98.80% accuracy of the article.</li>
<li><b>DSO2 / Partly reached.</b> We use 18 measurements instead of 30, and Taguchi needs 9 trials instead of 81. A lower threshold misses fewer cancers, but gives more false alarms.</li>
<li><b>DSO3 / Reached, as a prototype.</b> The method also works on other cell measurements. Each patient gets an explained score and, for mammograms, a suggested next step.</li>
<li><b>Beyond the notebook.</b> A pipeline repeats the work with one command, and the RoseCare application makes the results easy to explore.</li></ul>
<h3>Limits</h3><ul><li><b>Small tests.</b> Only 42 cancers in the main test. Our results have an uncertainty of about 2 points.</li><li><b>Test records used several times.</b> We checked several models on the same records, so the final results can be a little optimistic.</li>
<li><b>One model per dataset.</b> We do not know how the models would work in another hospital.</li><li><b>Old public data.</b> The datasets date from 1990 to 2007. Exams have changed since then.</li><li><b>No test with doctors.</b> Nobody has checked if the explanations really help them.</li></ul>
<h3>Possible improvements</h3><ol><li>Test the models on new patients, from another hospital, with the same measurements.</li><li>Repeat all the choices (measurements, settings, threshold) inside each round of cross-validation.</li>
<li>Add information to the mammograms, for example the images themselves.</li><li>Choose the threshold with doctors, using the real cost of each mistake.</li><li>Ask doctors to try the application and to judge the explanations.</li></ol>''' +
    box("LAST WORD", "Our project does not show that a machine can replace a doctor. It shows that a simple and well-explained model can be a useful second opinion."), toc="Conclusion")

# ------------------------------------------------------------------ 9 references
def doi(d):
    return f'<a href="https://doi.org/{d}">{d}</a>'


def url(u):
    return f'<a href="{u}">{u.replace("https://", "")}</a>'


refs = [("Scientific papers", [
    f"Rahman, M. A., Muniyandi, R. C., Albashish, D., Rahman, M. M., & Usman, O. L. (2021). Artificial neural network with Taguchi method for robust classification model to improve classification accuracy of breast cancer. <i>PeerJ Computer Science</i>, 7, e344. {doi('10.7717/peerj-cs.344')}",
    f"Wolberg, W. H., & Mangasarian, O. L. (1990). Multisurface method of pattern separation for medical diagnosis applied to breast cytology. <i>Proceedings of the National Academy of Sciences</i>, 87(23), 9193–9196. {doi('10.1073/pnas.87.23.9193')}",
    f"Wolberg, W. H., Street, W. N., & Mangasarian, O. L. (1994). Machine learning techniques to diagnose breast cancer from image-processed nuclear features of fine needle aspirates. <i>Cancer Letters</i>, 77(2–3), 163–171. {doi('10.1016/0304-3835(94)90099-X')}",
    f"Elter, M., Schulz-Wendtland, R., & Wittenberg, T. (2007). The prediction of breast cancer biopsy outcomes using two CAD approaches that both emphasize an intelligible decision process. <i>Medical Physics</i>, 34(11), 4164–4172. {doi('10.1118/1.2786864')}",
    f"Agarap, A. F. (2018). On breast cancer detection: an application of machine learning algorithms on the Wisconsin Diagnostic dataset. <i>ICMLSC 2018</i>. {doi('10.1145/3184066.3184080')}",
    f"Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model predictions. <i>Advances in Neural Information Processing Systems</i>, 30. {url('https://arxiv.org/abs/1705.07874')}",
    f"Bittner, R. B. (2010). Guide to mammography reports: BI-RADS terminology. <i>American Family Physician</i>, 82(2), 114–115. {url('https://www.aafp.org/pubs/afp/issues/2010/0715/p114.html')}"]),
  ("Public datasets (UCI Machine Learning Repository)", [
    f"Wolberg, W., Mangasarian, O., Street, N., & Street, W. (1993). <i>Breast Cancer Wisconsin (Diagnostic)</i>. {doi('10.24432/C5DW2B')}",
    f"Wolberg, W. (1990). <i>Breast Cancer Wisconsin (Original)</i>. {doi('10.24432/C5HP4Z')}", f"Elter, M. (2007). <i>Mammographic Mass</i>. {doi('10.24432/C53K6Z')}"]),
  ("Technical documentation", [
    f"scikit-learn. <i>MLPClassifier</i> (the neural network). {url('https://scikit-learn.org/stable/modules/generated/sklearn.neural_network.MLPClassifier.html')}",
    f"scikit-learn. <i>Cross-validation</i>. {url('https://scikit-learn.org/stable/modules/cross_validation.html')}",
    f"scikit-learn. <i>Tuning the decision threshold</i>. {url('https://scikit-learn.org/stable/modules/classification_threshold.html')}",
    f"Prefect. <i>Tasks</i>. {url('https://docs.prefect.io/v3/concepts/tasks')}", f"MLflow. <i>MLflow Tracking</i>. {url('https://mlflow.org/docs/latest/ml/tracking/')}"])]
n, out = 0, ""
for g, items in refs:
    out += f"<h3>{g}</h3><table class='refs'>"
    for it in items:
        n += 1
        out += f"<tr><td><b>[{n}]</b></td><td>{it}</td></tr>"
    out += "</table>"
page("refs", "9", "References", out + "<h3>Where our numbers come from</h3><p>The scores come from the saved results of our notebook, <code>MLA_breast_cancer_ANN_part1-2.ipynb</code>. Three elements were computed for this report, with the same data split and the same settings: "
     "the ROC curves on the test records, the F1 and AUC of the final test (section 7.9), and the correlation of 0.998 between radius and perimeter.</p>", toc="References")

page("appx", "A", "Appendix", "<h3>A.1 The 18 measurements kept for WDBC</h3>" + table(["Version", "Measurements"], [["<b>Mean</b> (5)", "radius, texture, area, concavity, concave points"], ["<b>Standard error</b> (5)", "radius, perimeter, area, compactness, concave points"],
    ["<b>Worst</b> (8)", "radius, texture, perimeter, area, smoothness, concavity, concave points, symmetry"]]) + "<h3>A.2 Meaning of the measurements</h3>" + table(["Measurement", "In simple words"], [["Radius, perimeter, area", "Size of the nucleus"], ["Texture", "How much the gray level changes inside the nucleus"],
    ["Smoothness", "How regular the edge is"], ["Compactness", "How compact the shape is"], ["Concavity, concave points", "How deep the dents of the edge are, and how many there are"], ["Symmetry", "How similar the two halves are"], ["Fractal dimension", "How rough the edge is, like a coastline"]], cls="tight") + '''
<h3>A.3 How to run the project</h3><ol><li>Install Python 3.12.</li><li>Open a terminal in the project folder and install the libraries of the application: <pre>python -m pip install -r app/requirements.txt</pre></li>
<li>To run the notebook too, add: <pre>python -m pip install notebook seaborn</pre></li><li>Start the application: <pre>python -m streamlit run app/app.py</pre></li><li>Run the pipeline alone: <pre>python app/pipeline.py "WDBC"</pre></li>
<li>See the history of the runs: <pre>python -m mlflow ui --backend-store-uri sqlite:///mlflow.db</pre></li></ol>
<p>The assistant needs a free Gemini key. All the other pages work without it.</p>
<h3>A.4 Content of the project folder</h3>''' + table(["File or folder", "Content"], [["<code>MLA_breast_cancer_ANN_part1-2.ipynb</code>", "The complete study"], ["<code>app/</code>", "The RoseCare application and the pipeline"], ["<code>data/external/</code>", "The two external datasets"], ["<code>results/</code>", "The grid search and the architecture figure"]], cls="tight"), toc="Appendix")

CSS = """
@page{size:210mm 297mm;margin:0}*{box-sizing:border-box}body{margin:0;font:10.3pt/1.5 'Segoe UI',sans-serif;color:#1d3035;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.page{width:210mm;height:297mm;padding:11mm 17mm 10mm;display:flex;flex-direction:column;break-after:page;overflow:hidden;position:relative;background:#fff}
.page:last-child{break-after:auto}header,footer{display:flex;justify-content:space-between;font-size:7.4pt;color:#00695f;flex:none}header{border-bottom:.3mm solid #cfdcda;padding-bottom:2.2mm;letter-spacing:.3pt}
footer{border-top:.3mm solid #cfdcda;padding-top:2mm;color:#5a6d70}footer b{color:#00695f}main{flex:1;min-height:0;padding-top:4mm}
h1{font:700 20pt/1.2 Georgia,serif;color:#173c43;margin:0 0 2.5mm}h1 span{color:#00695f;font:700 15pt 'Segoe UI';margin-right:4mm}h1 span:empty{display:none}h2{font-size:12.5pt;color:#00695f;margin:0 0 2.2mm;font-weight:600}
h3{font:700 11pt/1.3 Georgia,serif;color:#173c43;margin:3.4mm 0 1.3mm}p{margin:0 0 1.9mm}ul,ol{margin:0 0 2mm;padding-left:5.5mm}li{margin-bottom:.9mm}
.lead{color:#00695f;font-weight:600;font-size:11pt;margin-bottom:2.6mm}.note{font-size:8pt;color:#5a6d70}.small{font-size:8.5pt;color:#5a6d70}
table{width:100%;border-collapse:collapse;margin:1.3mm 0 2.4mm;font-size:9.2pt;line-height:1.38}th{background:#173c43;color:#fff;text-align:left;font-size:7.9pt;font-weight:600;padding:1.6mm 2mm}td{padding:1.4mm 2mm;border-bottom:.2mm solid #e3ebea;vertical-align:top}
.r{text-align:right}.hl td{background:#e3f4ee}.tight td{padding:.95mm 2mm}.tight{font-size:8.8pt}.box{background:#e3f4ee;border-left:1mm solid #00897b;padding:2.3mm 3.5mm;margin:3mm 0 0}.box b{color:#00695f;font-size:7.8pt;letter-spacing:.2pt}.box p{margin:.7mm 0 0}
figure{margin:1.5mm 0 2.4mm;text-align:center}figure img{max-width:100%;border:.2mm solid #e3ebea}figcaption{font-size:8pt;color:#5a6d70;margin-top:.8mm}
.two{display:grid;grid-template-columns:1fr 1fr;gap:6mm;align-items:start}.bad{color:#b23a2a}.blue{color:#3a6ea5}.ok{color:#00796b}a{color:#00695f;text-decoration:none}code,pre{font-family:Consolas,monospace;font-size:8.3pt}pre{background:#f1f5f4;margin:.7mm 0;padding:1mm 2.5mm}
.flow{display:flex;align-items:stretch;gap:1.2mm;margin:1.5mm 0 3mm}.flow div{flex:1;background:#e3f4ee;padding:2.5mm 2mm;text-align:center}.flow div:nth-of-type(2){background:#173c43;color:#fff}.flow div:last-child{background:#f9e3dc}.flow b{display:block;font-size:8.8pt}.flow span{font-size:7.7pt}.flow i{align-self:center;font-style:normal;color:#00695f}
.net{display:flex;gap:4mm;margin:1mm 0 2mm}.net div{flex:1;text-align:center;background:#e3f4ee;padding:2mm}.net .d{background:#173c43;color:#fff}.net b{display:block;font:700 17pt Georgia}.net span{display:block;font-size:7.8pt}.net i{align-self:center;font-style:normal;color:#00695f;font-size:15pt}
.formula{background:#173c43;color:#fff;text-align:center;font-size:11.5pt;padding:2.5mm;margin:2mm 0}.formula span{display:block;font-size:8.3pt;opacity:.85}
.split{display:flex;color:#fff;font-weight:600;font-size:8.6pt;margin-bottom:1.6mm}.split div{padding:2mm 3mm;background:#00695f}.split div+div{background:#173c43}
.cv div{display:flex;gap:1mm;margin-bottom:.8mm;align-items:center}.cv em{width:18mm;font-style:normal;font-size:8pt}.cv span{flex:1;background:#cfe8e1;height:4.6mm;text-align:center;font-size:7.4pt;color:#fff}.cv .t{background:#173c43}
.bars{display:grid;grid-template-columns:9mm 1fr;align-items:center;font-size:8.6pt}.bars p{grid-column:1/3;margin:0}.bar{display:flex;align-items:center;gap:2mm;padding:.6mm 0}.bar span{height:4mm;max-width:85%}.bar b{font-size:9pt}
.card{display:flex;gap:5mm;align-items:center;background:#f1f5f4;padding:2.5mm 4mm}.card>div{flex:none;font-size:8.6pt}.card>div:first-child b{display:block;font:700 18pt Georgia;color:#b23a2a}.card table{margin:0}.card td{padding:.7mm 2mm}
.gloss{font-size:8.9pt}.gloss td{padding:.82mm 2mm}.gloss td:first-child{width:43mm}.gloss .g td{background:#173c43;color:#fff;font-weight:600}.refs td{border:0;font-size:8.6pt;padding:.7mm 1.5mm}.refs td:first-child{width:9mm;color:#00695f}
#toc a{display:flex;color:#1d3035;padding:1.35mm 0;border-bottom:.2mm solid #e3ebea}#toc a span:first-child{flex:1}#toc a.s{padding-left:7mm;color:#4a5d60;font-size:9.1pt}#toc a:not(.s){font-weight:600}#toc a b{color:#00695f}
.cover{padding:0 22mm}.cover .band{height:9mm;background:#00695f;margin:0 -22mm}.cover main{padding-top:34mm}.kicker{color:#00695f;font-weight:700;font-size:9pt;letter-spacing:.6pt}.big{font:700 31pt/1.2 Georgia;color:#173c43;margin:5mm 0}.sub{font-size:13pt;color:#00695f;margin-bottom:13mm}
.kpis{display:flex;gap:5mm;margin-bottom:15mm}.kpis div{flex:1;background:#e3f4ee;padding:5mm;font-size:9pt}.kpis b{display:block;font:700 19pt Georgia;color:#173c43}.info{font-size:11pt;margin-bottom:16mm}.info td{padding:3mm 1mm}.info td:first-child{width:45mm;color:#00695f;font-weight:600}
"""
JS = """
const P=[...document.querySelectorAll('.page')],N=P.length;P.forEach((p,i)=>{const e=p.querySelector('.num');if(e)e.textContent=(i+1)+' / '+N});
const no=id=>P.findIndex(p=>p.id===id)+1;document.querySelectorAll('[data-ref]').forEach(a=>a.textContent=no(a.dataset.ref));
document.getElementById('toc').innerHTML=P.filter(p=>p.dataset.toc).map(p=>{let t=p.dataset.toc,s=t.startsWith('— '),n=p.querySelector('h1 span').textContent;return `<a class="${s?'s':''}" href="#${p.id}"><span>${s?t.slice(2):(n?n+'. ':'')+t}</span><b>${no(p.id)}</b></a>`}).join('');
"""
html = f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Breast Mass Classification with Neural Networks</title><style>{CSS}</style></head><body>{"".join(pages)}<script>{JS}</script></body></html>'

if __name__ == "__main__":
    (HERE / "report.html").write_text(html, encoding="utf-8")
    pdf = HERE / "Breast_Cancer_ANN_Report.pdf"
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        subprocess.run([EDGE, "--headless=new", "--disable-gpu", f"--user-data-dir={tmp}", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", (HERE / "report.html").as_uri()],
                       check=True, timeout=90, capture_output=True)
    print(len(pages), "pages ->", pdf)
