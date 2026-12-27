import numpy as np
from scipy.stats import pearsonr, spearmanr
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

def metrics(y, prediction):
    y,p = np.asarray(y,float),np.asarray(prediction,float)
    correlations = len(y)>1 and np.ptp(y)>0 and np.ptp(p)>0
    return {"mae":float(mean_absolute_error(y,p)),"rmse":float(np.sqrt(mean_squared_error(y,p))),
            "r2":float(r2_score(y,p)) if len(y)>1 else None,
            "pearson":float(pearsonr(y,p).statistic) if correlations else None,
            "spearman":float(spearmanr(y,p).statistic) if correlations else None}
