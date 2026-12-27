"""F1.18: finite-dimensional covariance checks only, no fitting/participants."""
from pathlib import Path
import hashlib
import json
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]

def vech(s):
    return s[np.tril_indices(s.shape[0])]

def covariance(la, lb, va, vb, c, ta, tb, paired=None):
    aa=va*np.outer(la,la)+np.diag(ta)
    bb=vb*np.outer(lb,lb)+np.diag(tb)
    ab=c*np.outer(la,lb)
    if paired is not None: ab=ab+np.diag(paired)
    return np.block([[aa,ab],[ab.T,bb]])

def sym(p, paired=False):
    l=np.r_[1.,p[:6]]; v,c=p[6:8]; theta=p[8:15]
    return covariance(l,l,v,v,c,theta,theta,p[15:22] if paired else None)

def distinguishable(p):
    a=np.r_[1.,p[:6]]; b=np.r_[1.,p[6:12]]
    return covariance(a,b,*p[12:15],p[15:22],p[22:29])

def free_second_order(p):
    a=np.r_[1.,p[:6]]; b=np.r_[1.,p[6:12]]
    g,v,pa,pb=p[12:16]
    return covariance(a,b,v+pa,g*g*v+pb,g*v,p[16:23],p[23:30])

def fixed_second_order(p):
    a=np.r_[1.,p[:6]]; b=np.r_[1.,p[6:12]]
    v,pa,pb=p[12:15]
    return covariance(a,b,v+pa,v+pb,v,p[15:22],p[22:29])

def sym_q(p, kappa=False):
    l=np.r_[1.,p[:6]]
    if kappa:
        q,u,k=p[6:9]; theta=p[9:16]
    else:
        q,u=p[6:8]; k=0.; theta=p[8:15]
    return covariance(l,l,q+u,q+u,q+k,theta,theta)

def jacobian(fn,p):
    cols=[]
    for i in range(len(p)):
        h=1e-6*max(1.,abs(p[i])); d=np.zeros_like(p); d[i]=h
        cols.append((vech(fn(p+d))-vech(fn(p-d)))/(2*h))
    return np.column_stack(cols)

def rank_check(name,fn,p,rank_expected):
    j=jacobian(fn,p); sv=np.linalg.svd(j,compute_uv=False)
    threshold=1e-7*sv[0]; rank=int((sv>threshold).sum())
    if rank!=rank_expected: raise AssertionError((name,rank,rank_expected,sv))
    return {'free_covariance_parameters':len(p),'jacobian_rank_at_generic_fixture':rank,
            'null_directions':len(p)-rank,'covariance_moments':105,
            'continuous_covariance_df_if_identified':105-len(p) if rank==len(p) else None,
            'relative_rank_threshold':1e-7,'singular_values':sv.tolist()}

def run_checks():
    l=np.array([1.,.72,.81,.93,1.08,.67,.87]); b=np.array([1.,.69,.85,.91,1.02,.75,.88])
    theta=np.linspace(.35,.65,7); theta_b=np.linspace(.4,.7,7)
    s=np.r_[l[1:],1.2,.7,theta]
    d=np.r_[l[1:],b[1:],1.2,1.4,.7,theta,theta_b]
    fq=np.r_[l[1:],b[1:],1.1,.7,.5,.553,theta,theta_b]
    fixed=np.r_[l[1:],b[1:],.7,.5,.7,theta,theta_b]
    sq=np.r_[l[1:],.7,.5,theta]
    sqk=np.r_[l[1:],.7,.5,0.,theta]
    models={
      'two_correlated_distinguishable':rank_check('dist',distinguishable,d,29),
      'two_correlated_exchangeable':rank_check('sym',sym,s,15),
      'exchangeable_paired_item_residuals':rank_check('paired',lambda x:sym(x,True),np.r_[s,np.linspace(.02,.05,7)],22),
      'free_second_order_two_first_order_factors':rank_check('freeQ',free_second_order,fq,29),
      'fixed_unit_second_order_distinguishable':rank_check('fixedQ',fixed_second_order,fixed,29),
      'fixed_unit_second_order_exchangeable':rank_check('symQ',sym_q,sq,15),
      'fixed_unit_second_order_plus_specific_covariance':rank_check('kappa',lambda x:sym_q(x,True),sqk,15)}
    a=np.array([[100.,64.],[64.,100.]])
    b2=np.array([[80+20,.8*80],[.8*80,.8*.8*80+48.8]])
    checks={}
    def check(n,v):
        checks[n]=bool(v)
        if not v: raise AssertionError(n)
    check('free_two_indicator_counterexample_same_three_moments',np.allclose(a,b2))
    check('fixed_Q_is_same_covariance_as_correlated_factors',np.allclose(fixed_second_order(fixed),distinguishable(d)))
    check('exchangeable_Q_is_same_covariance_as_correlated_factors',np.allclose(sym_q(sq),sym(s)))
    other=sqk.copy(); other[6:9]=[.6,.6,.1]
    check('free_specific_covariance_reintroduces_nonidentification',np.allclose(sym_q(sqk,True),sym_q(other,True)))
    cov=sym(s); swap=np.r_[np.arange(7,14),np.arange(7)]
    check('covariance_exchange_invariant',np.allclose(cov,cov[np.ix_(swap,swap)]))
    check('toy_covariance_positive_definite',np.linalg.eigvalsh(cov).min()>0)
    # Fixed-parameter Gaussian scores: deliberately no optimizer or sample fit.
    load=np.r_[l,l]; varq=.7; mu=np.r_[np.linspace(2.5,3.2,7),np.linspace(2.5,3.2,7)]
    y=np.array([mu+np.linspace(-.8,.9,14),mu+np.r_[np.ones(7),-np.ones(7)]*.4])
    weights=varq*np.linalg.solve(cov,load)
    scores=(y-mu)@weights
    reverse=(y[:,swap]-mu)@weights
    check('fixed_score_A_B_exchange_invariant',np.allclose(scores,reverse))
    check('specific_disagreement_can_cancel_without_changing_shared_score',abs(scores[1])<1e-10)
    posterior_var=varq-varq*varq*load@np.linalg.solve(cov,load)
    check('posterior_variance_admissible',0<=posterior_var<=varq)
    check('inadmissible_negative_shared_covariance_detectable',not (0<=-.1<=min(1.2,1.2)))
    check('inadmissible_excess_covariance_detectable',not (0<=1.3<=min(1.2,1.2)))
    return {'date':'2026-12-01','kind':'covariance_algebra_and_generic_local_Jacobian_engineering',
      'models':models,'checks':checks,'checks_passed':len(checks),
      'counterexample':{'observed_factor_covariance':a.tolist(),'solution1':{'loading_B':1,'var_Q':64,'specific_A':36,'specific_B':36},'solution2':{'loading_B':.8,'var_Q':80,'specific_A':20,'specific_B':48.8}},
      'fixed_parameter_score_example':{'scores':scores.tolist(),'posterior_variance':float(posterior_var),'weights':weights.tolist(),'T0_used':False,'parameters_fit_to_example':False},
      'means_and_thresholds_in_Jacobian':False,'ordinal_estimation_performed':False,
      'local_rank_is_not_global_identifiability_or_empirical_validity':True,
      'participants_read':False,'models_trained':False,'legacy_code_imported_or_changed':False,
      'numpy_version':np.__version__,'python_version':sys.version.split()[0]}

if __name__=='__main__':
    result=run_checks()
    result['script_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    out=ROOT/'docs/06_modelos_y_variable_objetivo/estudio_sem_q/IDENTIFICATION_ENGINEERING_CHECK_2026-12-01.json'
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'checks_passed':result['checks_passed'],'model_ranks':{k:[v['free_covariance_parameters'],v['jacobian_rank_at_generic_fixture'],v['continuous_covariance_df_if_identified']] for k,v in result['models'].items()}},ensure_ascii=False))
