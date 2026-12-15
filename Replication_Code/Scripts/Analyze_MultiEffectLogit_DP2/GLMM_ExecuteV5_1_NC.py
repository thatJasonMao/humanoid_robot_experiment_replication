import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_curve, auc
from pymer4.models import Lmer

current_version = "V5_1_DP2_NC"


if __name__ == "__main__":
    df = pd.read_excel("Final_Data_Chain.xlsx", sheet_name="Data_Chain_Trim")

    df = df.rename(columns={'3D': 'ThreeD'})

    scaler = StandardScaler()
    cont_vars = ['GSE', 'ITS', 'Age', 'Familiarity', 'FollowTendency', 'SelfDecideTendency', 'FollowRate', 'Level']
    df[[col + '_scaled' for col in cont_vars]] = scaler.fit_transform(df[cont_vars])

    categorical_vars = ['Gender', 'ThreeD', 'XR', 'LeaderType', 'MetroFrequency']
    for col in categorical_vars:
        df[col] = df[col].astype('category')

    terms = [col + "_scaled" for col in cont_vars] + [f"C({col})" for col in categorical_vars]
    formula = "DP1_Result ~ " + " + ".join(terms) + " + (1|SubjectName)"

    model = Lmer(formula, data=df, family='binomial')
    model.fit(summarize=False)

    os.makedirs("Results", exist_ok=True)
    fixed_effects = model.coefs[["Estimate", "SE"]].rename_axis("Variable")
    fixed_effects.to_csv(f"Results/fixed_effects_{current_version}.csv", encoding="utf-8-sig")

    pred_probs = np.asarray(model.predict(
        df, use_rfx=True, pred_type="response", skip_data_checks=True, verify_predictions=False
    ))

    fpr, tpr, _ = roc_curve(df['DP1_Result'], pred_probs)
    roc_auc = auc(fpr, tpr)

    plt.figure(figsize=(12, 12))
    plt.rcParams['font.family'] = 'Arial'
    plt.rcParams['font.size'] = 55

    plt.plot([0, 1], [0, 1], color='navy', lw=6, linestyle='--')
    plt.plot(fpr, tpr, color='darkorange', lw=6, label=f'AUC = {roc_auc:.3f}')
    plt.title('Logistic ROC', fontsize=75)

    plt.legend(loc="lower right", fontsize=60)

    plt.tick_params(axis='both', labelsize=75)

    plt.savefig(f'Results/NC_roc_curve_{current_version}.png', dpi=600, bbox_inches='tight', transparent=True)
    plt.close()
