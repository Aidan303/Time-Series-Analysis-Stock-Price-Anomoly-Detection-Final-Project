import json

# Load the notebook with UTF-8 encoding
with open('AR_Baseline_Model.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

# Replace Cell 14 (index 26) with a more robust version
grid_search_cell_code = {
    'cell_type': 'code',
    'execution_count': None,
    'metadata': {},
    'outputs': [],
    'source': [
        'import numpy as np\n',
        'import pandas as pd\n',
        'from statsmodels.tsa.statespace.sarimax import SARIMAX\n',
        'import warnings\n',
        'warnings.filterwarnings("ignore")\n',
        '\n',
        'print("Running SARIMAX parameter grid search...")\n',
        'print("Testing combinations with higher maxiter for better convergence.\\n")\n',
        '\n',
        '# Smaller, more targeted parameter ranges\n',
        'p_range = [0, 1, 2]\n',
        'd_range = [0, 1]\n',
        'q_range = [0, 1, 2]\n',
        'P_range = [0, 1]\n',
        'D_range = [0, 1]\n',
        'Q_range = [0, 1]\n',
        '\n',
        'results_list = []\n',
        'best_aic = np.inf\n',
        'best_params = None\n',
        'best_model = None\n',
        'count = 0\n',
        'successful = 0\n',
        'failed = 0\n',
        '\n',
        'for p in p_range:\n',
        '    for d in d_range:\n',
        '        for q in q_range:\n',
        '            for P in P_range:\n',
        '                for D in D_range:\n',
        '                    for Q in Q_range:\n',
        '                        count += 1\n',
        '                        try:\n',
        '                            model = SARIMAX(train,\n',
        '                                          order=(p, d, q),\n',
        '                                          seasonal_order=(P, D, Q, 252),\n',
        '                                          enforce_stationarity=False,\n',
        '                                          enforce_invertibility=False)\n',
        '                            \n',
        '                            # Try with higher maxiter for convergence\n',
        '                            results = model.fit(disp=False, maxiter=200, low_memory=True)\n',
        '                            \n',
        '                            # Check if AIC is valid (finite)\n',
        '                            if np.isfinite(results.aic):\n',
        '                                successful += 1\n',
        '                                results_list.append({\n',
        '                                    "params": (p, d, q, P, D, Q),\n',
        '                                    "aic": results.aic,\n',
        '                                    "bic": results.bic,\n',
        '                                    "model": results\n',
        '                                })\n',
        '                                \n',
        '                                if results.aic < best_aic:\n',
        '                                    best_aic = results.aic\n',
        '                                    best_params = (p, d, q, P, D, Q)\n',
        '                                    best_model = results\n',
        '                                    print(f"New best: {best_params} | AIC: {best_aic:.2f}")\n',
        '                            else:\n',
        '                                failed += 1\n',
        '                        except Exception as e:\n',
        '                            failed += 1\n',
        '\n',
        'print(f"\\nSearch complete!")\n',
        'print(f"Total tested: {count} | Successful: {successful} | Failed: {failed}")\n',
        '\n',
        'if results_list:\n',
        '    sorted_results = sorted(results_list, key=lambda x: x["aic"])[:5]\n',
        '    print(f"\\n=== Top 5 Best Parameters by AIC ===\")\n',
        '    for i, res in enumerate(sorted_results, 1):\n',
        '        p, d, q, P, D, Q = res[\'params\']\n',
        '        print(f"{i}. ({p},{d},{q})x({P},{D},{Q}) | AIC: {res[\'aic\']:>10.2f}")\n',
        '    print(f"\\nBest parameters to try: {best_params}\")\n',
        'else:\n',
        '    print("\\nNo valid models found with this search space.")\n',
        '    print("RECOMMENDATION: Try using the original (non-detrended) data instead.")\n'
    ]
}

# Replace cell 26 (the grid search code cell)
nb['cells'][26] = grid_search_cell_code

# Save the notebook with UTF-8 encoding
with open('AR_Baseline_Model.ipynb', 'w', encoding='utf-8') as f:
    json.dump(nb, f, indent=1)

print('Successfully updated Cell 14 with more robust grid search')
