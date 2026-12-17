from pathlib import Path
import io, warnings
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import joblib
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split, KFold, cross_val_score
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
warnings.filterwarnings('ignore')

ROOT=Path(__file__).parent
DATA=ROOT/'data'/'infrared_thermography_temperature.csv'
TARGETS=['aveOralF','aveOralM']
DROP=['SubjectID']+TARGETS
st.set_page_config(page_title='ThermoSense | Infrared Temperature Regression',page_icon='🌡️',layout='wide')
st.markdown('''<style>
.block-container{max-width:1450px;padding-top:1.2rem}
.hero{padding:26px 30px;background:linear-gradient(115deg,#12364a,#147d78);color:white;border-radius:20px;margin-bottom:20px}
.hero h1{color:white;margin:0 0 6px;font-size:2rem}.hero p{color:#d8f4ef;margin:0}
[data-testid="stMetric"]{padding:15px;background:var(--secondary-background-color);border:1px solid rgba(128,128,128,.18);border-radius:14px}
.note{padding:14px 17px;background:var(--secondary-background-color);border-left:4px solid #e6a23c;border-radius:8px}
</style>''',unsafe_allow_html=True)
with st.sidebar:
 st.markdown('## 🌡️ ThermoSense')
 theme=st.radio('Theme',['Light','Dark'])
 if theme=='Dark': st.markdown('<style>[data-testid="stAppViewContainer"],[data-testid="stHeader"]{background:#0d141b;color:#edf3f7}[data-testid="stSidebar"]{background:#111d27;color:#edf3f7}</style>',unsafe_allow_html=True)
 else: st.markdown('<style>[data-testid="stAppViewContainer"],[data-testid="stHeader"]{background:#f5f9fb;color:#183044}[data-testid="stSidebar"]{background:#eaf1f4;color:#183044}</style>',unsafe_allow_html=True)
 st.caption('Educational regression project · not a clinical device')
 user_csv=st.file_uploader('Optional: upload a compatible CSV',type=['csv'])
 target=st.selectbox('Oral-temperature target',['aveOralF','aveOralM'],format_func=lambda x: {'aveOralF':'Fast mode (aveOralF)','aveOralM':'Monitor mode (aveOralM)'}[x])
 split=st.slider('Test-set size (%)',15,35,20,5)
 seed=st.number_input('Random seed',0,9999,42)

@st.cache_data
def load_data(raw=None):
 return pd.read_csv(io.BytesIO(raw)) if raw is not None else pd.read_csv(DATA)
try: df=load_data(user_csv.getvalue() if user_csv else None)
except Exception as e: st.error(f'Could not load CSV: {e}');st.stop()
if target not in df.columns: st.error(f'Missing required target column: {target}');st.stop()
features=[c for c in df.columns if c not in DROP]
if not features: st.error('No predictors were found after excluding identifiers and oral-temperature targets.');st.stop()

@st.cache_resource
def fit_models(data, target_name, feature_cols, test_size, random_seed):
 X=data[feature_cols].copy(); y=pd.to_numeric(data[target_name],errors='coerce')
 valid=y.notna(); X=X.loc[valid].copy();y=y.loc[valid]
 num=X.select_dtypes(include=np.number).columns.tolist();cat=[c for c in X.columns if c not in num]
 prep=ColumnTransformer([('num',Pipeline([('impute',SimpleImputer(strategy='median')),('scale',StandardScaler())]),num),('cat',Pipeline([('impute',SimpleImputer(strategy='most_frequent')),('ohe',OneHotEncoder(handle_unknown='ignore'))]),cat)])
 Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=test_size,random_state=random_seed)
 candidates={'Linear Regression':LinearRegression(),'Decision Tree':DecisionTreeRegressor(max_depth=5,min_samples_leaf=8,random_state=random_seed),'Random Forest':RandomForestRegressor(n_estimators=350,min_samples_leaf=3,max_features=1.0,n_jobs=-1,random_state=random_seed)}
 cv=KFold(n_splits=5,shuffle=True,random_state=random_seed); out={}; rows=[]
 for name,est in candidates.items():
  pipe=Pipeline([('prep',prep),('model',est)])
  cv_scores=cross_val_score(pipe,Xtr,ytr,cv=cv,scoring='r2',n_jobs=-1)
  pipe.fit(Xtr,ytr); train_pred=pipe.predict(Xtr); test_pred=pipe.predict(Xte)
  p=pipe.named_steps['prep'].transform(Xtr.iloc[:1]).shape[1]
  def adj(r2,n,p): return float(1-(1-r2)*(n-1)/(n-p-1)) if n>p+1 else np.nan
  r2train=r2_score(ytr,train_pred);r2test=r2_score(yte,test_pred)
  rows.append({'Model':name,'CV R² mean':cv_scores.mean(),'CV R² std':cv_scores.std(),'Train R²':r2train,'Train Adj R²':adj(r2train,len(ytr),p),'Test R²':r2test,'Test Adj R²*':adj(r2test,len(yte),p),'Test MAE (°C)':mean_absolute_error(yte,test_pred),'Test RMSE (°C)':mean_squared_error(yte,test_pred)**.5,'Encoded p':p})
  out[name]=(pipe,test_pred)
 return pd.DataFrame(rows).sort_values('CV R² mean',ascending=False),out,Xtr,Xte,ytr,yte

st.markdown('<div class="hero"><div style="text-transform:uppercase;letter-spacing:.12em;font-size:.78rem">Regression learning lab · UCI dataset 925</div><h1>ThermoSense: Can facial thermal data estimate oral temperature?</h1><p>Explore the dataset, inspect correlated thermal readings, compare three regression models, and learn why metrics need context.</p></div>',unsafe_allow_html=True)
st.warning('Educational research exercise only. This app predicts recorded oral thermometer readings from a specific study dataset. It does not measure core body temperature, diagnose fever, or provide medical advice.')
tabs=st.tabs(['Overview','Deep EDA','Model comparison','Learn: objective & solution'])
with tabs[0]:
 y=pd.to_numeric(df[target],errors='coerce'); n=len(df);miss=int(df.isna().sum().sum())
 c=st.columns(4);c[0].metric('Subjects / rows',f'{n:,}');c[1].metric('Predictors',len(features));c[2].metric('Target mean',f'{y.mean():.2f} °C');c[3].metric('Missing cells',f'{miss:,}')
 left,right=st.columns([1.15,1])
 with left:
  st.subheader('Target distribution')
  st.plotly_chart(px.histogram(df,x=target,nbins=28,marginal='box',color_discrete_sequence=['#167d76'],labels={target:f'{target} (°C)'}),use_container_width=True)
 with right:
  st.subheader('Target summary')
  st.dataframe(y.describe(percentiles=[.01,.05,.25,.5,.75,.95,.99]).to_frame('°C'),use_container_width=True)
  if all(t in df for t in TARGETS):
   st.write('Fast vs monitor oral-measurement modes')
   st.metric('Pearson correlation',f'{df[TARGETS].corr().iloc[0,1]:.3f}')
 st.markdown('<div class="note"><b>Study framing:</b> the outcome is oral temperature measured with a thermometer. The predictors include thermal-camera readings, room conditions, and demographic categories. It is not a direct prediction from raw image pixels.</div>',unsafe_allow_html=True)
 st.subheader('Dataset schema and data-quality scan')
 scan=pd.DataFrame({'Column':df.columns,'Data type':df.dtypes.astype(str).values,'Missing':df.isna().sum().values,'Unique':df.nunique().values})
 st.dataframe(scan,use_container_width=True,hide_index=True)
 st.download_button('Download dataset copy',df.to_csv(index=False).encode(),file_name='infrared_thermography_temperature.csv',mime='text/csv')

with tabs[1]:
 st.subheader('Deep EDA')
 e=st.tabs(['Quality & distributions','Correlations','Feature vs target','Outliers & groups'])
 with e[0]:
  col1,col2=st.columns(2)
  with col1:
   st.markdown('**Dataset audit**')
   st.json({'shape':list(df.shape),'duplicate_rows':int(df.duplicated().sum()),'duplicate_subject_ids':int(df['SubjectID'].duplicated().sum()) if 'SubjectID' in df else None,'unique_subject_ids':int(df['SubjectID'].nunique()) if 'SubjectID' in df else None,'missing_by_column':df.isna().sum().to_dict()})
   st.markdown('**Numeric descriptive statistics**')
   st.dataframe(df.select_dtypes(include=np.number).describe().T,use_container_width=True,height=380)
  with col2:
   ndf=df[features].select_dtypes(include=np.number)
   if len(ndf.columns):
    sel=st.selectbox('Numeric feature distribution',ndf.columns,key='dist')
    st.plotly_chart(px.histogram(df,x=sel,nbins=30,marginal='box',color_discrete_sequence=['#16877d']),use_container_width=True)
    st.plotly_chart(px.scatter(df,x=sel,y=target,color='Gender' if 'Gender' in df else None,labels={target:f'{target} (°C)'}),use_container_width=True)
 with e[1]:
  nums=df[features].select_dtypes(include=np.number).columns.tolist()
  corr=df[nums+[target]].corr(numeric_only=True)
  st.plotly_chart(px.imshow(corr,text_auto='.2f',color_continuous_scale='RdBu_r',zmin=-1,zmax=1,title='Pearson correlation matrix'),use_container_width=True)
  pairs=[]
  for i,a in enumerate(nums):
   for b in nums[i+1:]: pairs.append((a,b,float(df[a].corr(df[b]))))
  pair_df=pd.DataFrame(pairs,columns=['Feature A','Feature B','Pearson r'])
  pair_df['Absolute r']=pair_df['Pearson r'].abs()
  st.markdown('**Most correlated predictor pairs**')
  st.dataframe(pair_df.sort_values('Absolute r',ascending=False).head(20).drop(columns='Absolute r'),use_container_width=True,hide_index=True)
  st.caption('High pairwise correlation means overlapping linear information. It may destabilize Linear Regression coefficients; it does not automatically improve prediction or Adjusted R².')
 with e[2]:
  cats=df[features].select_dtypes(exclude=np.number).columns.tolist()
  nums=df[features].select_dtypes(include=np.number).columns.tolist()
  chosen=st.selectbox('Choose feature to compare against target',nums+cats,key='targetfeature')
  if chosen in nums:
   st.plotly_chart(px.scatter(df,x=chosen,y=target,color='Gender' if 'Gender' in df else None,opacity=.7),use_container_width=True)
   tmp=df[[chosen,target]].corr().iloc[0,1];st.metric('Pearson correlation with target',f'{tmp:.3f}')
  else:
   g=df.groupby(chosen)[target].agg(['count','mean','std']).reset_index().sort_values('mean',ascending=False)
   st.plotly_chart(px.box(df,x=chosen,y=target,color=chosen,points='outliers'),use_container_width=True);st.dataframe(g,use_container_width=True,hide_index=True)
 with e[3]:
  nums=df[features].select_dtypes(include=np.number).columns
  records=[]
  for col in nums:
   s=df[col].dropna();q1=s.quantile(.25);q3=s.quantile(.75);iqr=q3-q1
   records.append({'Feature':col,'Min':s.min(),'Q1':q1,'Median':s.median(),'Q3':q3,'Max':s.max(),'IQR-flagged rows':int(((s<q1-1.5*iqr)|(s>q3+1.5*iqr)).sum())})
  st.dataframe(pd.DataFrame(records).sort_values('IQR-flagged rows',ascending=False),use_container_width=True,hide_index=True)
  st.caption('IQR fences flag observations for investigation. They are not evidence that valid measurements should be deleted.')
  if 'Gender' in df and 'Age' in df:
   st.markdown('**Target by demographic groups (descriptive only)**')
   st.dataframe(df.groupby(['Gender','Age'],observed=True)[target].agg(['count','mean','std']).reset_index(),use_container_width=True,hide_index=True)

with tabs[2]:
 st.subheader('Linear Regression vs Decision Tree vs Random Forest')
 st.write('The workflow uses the same train/test rows, preprocessing strategy, and target for all three models. Model ranking uses mean 5-fold CV R² on the training partition; final performance is checked on untouched test rows.')
 metrics,models,Xtr,Xte,ytr,yte=fit_models(df,target,features,split/100,int(seed))
 st.dataframe(metrics.style.format({c:'{:.4f}' for c in metrics.columns if c not in ['Model','Encoded p']}).format({'Encoded p':'{:.0f}'}),use_container_width=True,hide_index=True)
 st.markdown('<div class="note"><b>Adjusted R² caveat:</b> classical Adjusted R² is derived for linear regression with a well-defined parameter count. For decision trees and random forests, “Test Adj R²*” uses the number of one-hot encoded input columns as p, so it is only a rough complexity-penalty comparison—not a statistically valid model-selection criterion. Compare CV R², held-out R², MAE and RMSE as well.</div>',unsafe_allow_html=True)
 left,right=st.columns(2)
 with left:
  plot=metrics.melt(id_vars='Model',value_vars=['CV R² mean','Train R²','Test R²'],var_name='Metric',value_name='R²')
  st.plotly_chart(px.bar(plot,x='Model',y='R²',color='Metric',barmode='group',title='Model fit: train, CV and held-out test'),use_container_width=True)
 with right:
  err=[]
  for name,(pipe,pred) in models.items():
   err.append(pd.DataFrame({'Model':name,'Actual':yte.to_numpy(),'Predicted':pred,'Residual':yte.to_numpy()-pred}))
  errors=pd.concat(err,ignore_index=True)
  st.plotly_chart(px.box(errors,x='Model',y='Residual',color='Model',title='Held-out residual spread (actual − predicted)'),use_container_width=True)
 st.markdown('**Actual vs predicted on the same held-out subjects**')
 chosen=st.selectbox('Model to inspect',list(models),key='inspect_model')
 chosenpipe,pred=models[chosen]
 plotdata=pd.DataFrame({'Actual':yte.to_numpy(),'Predicted':pred})
 fig=px.scatter(plotdata,x='Actual',y='Predicted',opacity=.75,title=f'{chosen}: held-out predictions')
 low=min(plotdata.min());high=max(plotdata.max());fig.add_trace(go.Scatter(x=[low,high],y=[low,high],mode='lines',name='Ideal prediction',line=dict(dash='dash')))
 st.plotly_chart(fig,use_container_width=True)
 st.download_button('Download model comparison metrics',metrics.to_csv(index=False).encode(),file_name='regression_model_comparison.csv',mime='text/csv')
 buffer=io.BytesIO();joblib.dump({'model':chosenpipe,'target':target,'features':features,'test_metrics':metrics.loc[metrics.Model==chosen].to_dict('records')[0]},buffer)
 st.download_button('Download selected fitted pipeline',buffer.getvalue(),file_name='thermosense_model.joblib',mime='application/octet-stream')

with tabs[3]:
 st.subheader('Project objective, challenges and solution')
 st.markdown('### Objective')
 st.write('Estimate one of the dataset’s reference oral-temperature measurements (`aveOralF` fast mode or `aveOralM` monitor mode) from environmental conditions, demographics and facial thermal-image summary features. Treat it as a regression-learning exercise, not a clinical tool.')
 st.markdown('### Challenges and how this project addresses them')
 ch=pd.DataFrame([
 ['Small, narrow-range sample','Only 1,020 subjects; oral temperatures cluster around normal values.','Use held-out evaluation and 5-fold CV; report MAE/RMSE in °C, not only R². Avoid claiming broad clinical generalization.'],
 ['Many correlated thermal readings','Related left/right, max/average and face-region readings overlap.','EDA correlation heatmap/pair table; compare OLS and tree ensembles; explain coefficient instability and avoid calling correlation “free accuracy”.'],
 ['Two possible targets','Fast-mode and monitor-mode oral measurements are separate outcomes.','Select one target at a time; keep both target columns out of predictors to prevent target leakage.'],
 ['Categorical inputs','Gender, Age and Ethnicity are categories, not ordered numeric values.','One-hot encode inside a pipeline; use unknown-safe encoding for future categories.'],
 ['Different model behavior','OLS assumes an additive linear form; trees split the feature space; forests average many trees.','Compare training, CV and test metrics plus residual plots to reveal underfit/overfit.'],
 ['Metric misuse','Adjusted R² is an OLS degrees-of-freedom correction and does not capture forest/tree complexity.','Show adjusted R² as requested, label the tree/forest version a heuristic, and prioritize CV/test R² plus error-in-°C.'],
 ['Potential deployment overclaim','Study data/device/conditions may not match a new camera, room or population.','State scope and limitations prominently; no diagnosis, fever screening or treatment decisions from this demo.']
 ],columns=['Challenge','Why it matters','Project solution'])
 st.dataframe(ch,use_container_width=True,hide_index=True)
 st.markdown('### The modeling flow')
 for title,body in [('1 · Import and inspect','Load the official UCI CSV; inspect 1,020 rows, dtypes, target spread, missingness and duplicate identifiers.'),('2 · Define predictors and target','Drop SubjectID and both target columns from X. Choose only one oral-temperature mode as y.'),('3 · Split before fitting transformations','Hold out 20% (adjustable). Fit imputers, scaling and one-hot encoding within each model pipeline.'),('4 · Cross-validate and compare','Use shuffled 5-fold CV on training data. Compare Linear Regression, shallow Decision Tree and Random Forest.'),('5 · Evaluate and diagnose','Report CV R², Train/Test R², adjusted R² with caveat, MAE, RMSE, prediction scatter and residual spread.'),('6 · Export reproducibly','Download model pipeline and metric table. Record data source, target, split seed, feature schema and limitations.')]:
  with st.expander(title):st.write(body)
 st.info('The data source includes de-identified study records. Use the required citations in README/GitHub. Always follow dataset terms and do not present this work as medical validation.')

st.divider()
st.caption('ThermoSense learning project · Data: UCI dataset 925 / PhysioNet · For education and research only.')
