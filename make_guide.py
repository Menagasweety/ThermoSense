from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

OUT='/home/ubuntu/thermo_temp_project/THERMOSENSE_LEARNER_GUIDE.docx'
doc=Document();sec=doc.sections[0];sec.top_margin=Inches(.7);sec.bottom_margin=Inches(.65);sec.left_margin=Inches(.75);sec.right_margin=Inches(.75)
styles=doc.styles
styles['Normal'].font.name='Aptos';styles['Normal']._element.rPr.rFonts.set(qn('w:eastAsia'),'Aptos');styles['Normal'].font.size=Pt(10.5);styles['Normal'].paragraph_format.space_after=Pt(5)
for name,size,color in [('Title',31,'153B55'),('Heading 1',20,'153B55'),('Heading 2',14,'147D78'),('Heading 3',11,'147D78')]:
 s=styles[name];s.font.name='Aptos Display' if name=='Title' else 'Aptos';s._element.rPr.rFonts.set(qn('w:eastAsia'),s.font.name);s.font.size=Pt(size);s.font.bold=True;s.font.color.rgb=RGBColor.from_string(color);s.paragraph_format.space_before=Pt(13);s.paragraph_format.space_after=Pt(5)

def shade(cell,fill):
 tc=cell._tc.get_or_add_tcPr();e=OxmlElement('w:shd');e.set(qn('w:fill'),fill);tc.append(e)
def table(headers,rows):
 t=doc.add_table(rows=1,cols=len(headers));t.style='Light Shading Accent 1';t.alignment=WD_TABLE_ALIGNMENT.CENTER
 for i,h in enumerate(headers):
  c=t.rows[0].cells[i];c.text=h;shade(c,'153B55');r=c.paragraphs[0].runs[0];r.bold=True;r.font.color.rgb=RGBColor(255,255,255);r.font.size=Pt(8.5)
 for row in rows:
  cells=t.add_row().cells
  for i,val in enumerate(row):
   cells[i].text=str(val);cells[i].vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
   for par in cells[i].paragraphs:
    par.paragraph_format.space_after=Pt(2)
    for run in par.runs:run.font.size=Pt(8.25)
 return t
def para(text='',style=None,center=False):
 x=doc.add_paragraph(style=style);x.add_run(text)
 if center:x.alignment=WD_ALIGN_PARAGRAPH.CENTER
 return x
def bullets(items):
 for item in items:para(item,'List Bullet')
def numbers(items):
 for item in items:para(item,'List Number')

h=sec.header.paragraphs[0];h.text='THERMOSENSE  /  INFRARED THERMOGRAPHY REGRESSION';h.style='Caption';h.alignment=WD_ALIGN_PARAGRAPH.RIGHT
f=sec.footer.paragraphs[0];f.alignment=WD_ALIGN_PARAGRAPH.CENTER;f.add_run('ThermoSense learning guide  •  ');fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');f._p.append(fld)

# Cover
para('PROJECT LEARNING GUIDE','Subtitle',True)
t=doc.add_paragraph(style='Title');t.alignment=WD_ALIGN_PARAGRAPH.CENTER;t.add_run('ThermoSense')
para('Infrared thermography se oral temperature regression',center=True)
para('EDA · Linear Regression · Decision Tree · Random Forest · R² · Adjusted R²',center=True)
para('UCI Machine Learning Repository · Dataset 925 · 1,020 study subjects',center=True)
para('A practical Hinglish guide: objective kya hai, dataset ka har feature kya batata hai, challenges kaise solve hote hain, aur metrics ko sahi tarah kaise compare karna hai.',center=True)
para('Project lifecycle','Heading 2')
table(['Stage','Is project mein kya hota hai'],[['Understand','Source, target, subject IDs aur feature meanings verify karo.'],['Explore','Target spread, missingness, groups, correlation aur outliers check karo.'],['Prepare','SubjectID aur target columns X se hatao; categories encode karo.'],['Model','Linear Regression, Decision Tree aur Random Forest compare karo.'],['Evaluate','CV R², test R², adjusted R², MAE, RMSE aur residuals dekho.'],['Communicate','Challenge, solution, caveat, citation aur non-clinical scope likho.']])
para('Safety note: ye sirf educational regression project hai. Model measured oral thermometer readings ka estimate karta hai. Ye core body temperature, diagnosis, fever screening, ya medical advice nahi deta.')
doc.add_page_break()

para('1. Project ka objective kya hai?','Heading 1')
para('Objective hai facial thermal-camera summary features aur environment/demographic data se ek reference oral-temperature target predict karna. UCI file mein do alag labels hain: `aveOralF` (fast mode) aur `aveOralM` (monitor mode). App ek run mein ek target select karne deta hai.')
para('Yahaan “body temperature” ko precise bolna zaroori hai. Dataset ka target oral thermometer se measured temperature hai, core temperature nahi. Model raw thermal image par kaam nahi karta; CSV mein image se nikale gaye summary readings hain.')
para('Why this project?','Heading 2')
bullets(['Healthcare-adjacent, uncommon tabular regression project; typical house-price/salary example nahi.','Multiple nearby facial regions ke temperature summaries correlated hain, so EDA and multicollinearity learning ka strong example milta hai.','Teen model families compare karte hain: linear baseline, a single decision tree, aur tree ensemble.','Metric literacy seekhne ko milti hai: R²/Adjusted R² ke saath Celsius mein MAE/RMSE bhi dekho.'])

para('2. Dataset ka source aur structure','Heading 1')
para('Dataset UCI Machine Learning Repository ka “Infrared Thermography Temperature”, dataset 925 hai. UCI record 1,020 rows aur 33 predictor fields batata hai. Downloaded CSV mein do `Distance` values blank hain, halanki UCI summary no missing values kehti hai. Har row ka `SubjectID` unique hai. CSV 36 columns ka hai: ek identifier + do targets + 33 predictors. Numeric imputer dono blanks ko training-fold median se handle karta hai.')
para('Data originally PhysioNet par “Facial and oral temperature data from a large set of human subject volunteers” ke naam se host hota hai. Dataset page ise de-identified study data, Open Access aur CC0 1.0 batata hai. Repository mein official citations preserve karo.')
table(['Field group','Count / columns','Purpose'],[['Identifier','SubjectID','Subject matching/checking ke liye; predictor ke roop mein use nahi.'],['Targets','aveOralF, aveOralM','Oral thermometer readings; ek baar mein ek target select hota hai.'],['Demographics','Gender, Age, Ethnicity','Categorical context; one-hot encode hote hain.'],['Environment / calibration','T_atm, Humidity, Distance, T_offset1','Room and camera measurement conditions.'],['Facial thermal predictors','29 columns','Canthus, forehead, face maximum aur mouth-region image summaries.']])

para('3. Har feature ka matlab','Heading 1')
para('Targets aur identifier','Heading 2')
table(['Column','Meaning','Model mein role'],[['SubjectID','Study subject ka ID.','Drop from X: ID memorization se bachna.'],['aveOralF','Oral thermometer temperature, fast mode.','Option A: y target.'],['aveOralM','Oral thermometer temperature, monitor mode.','Option B: y target.']])
para('Demographic and environment features','Heading 2')
table(['Feature','Dataset meaning','Type / note'],[['Gender','Male / Female category.','Categorical; one-hot.'],['Age','Age ranges, exact age nahi.','Categorical; ranges ka natural order model ko numeric value jaisa nahi diya.'],['Ethnicity','Study record ki ethnicity category.','Categorical; fairness/proxy analysis ke bina interpretation nahi.'],['T_atm','Ambient/room temperature.','Continuous environment measure.'],['Humidity','Relative humidity.','Continuous environment measure.'],['Distance','Subject aur IRT camera ke beech distance.','Continuous capture setup measure.'],['T_offset1','Set aur measured blackbody temperature ka difference.','Calibration / instrument condition.']])
para('Thermal feature names','Heading 2')
para('Ye columns thermal image ke selected facial region se calculated temperatures hain. “Max” maximum-pixel type summary ko indicate karta hai; “ave” average type summary ko. Similar region/left-right/max/average readings overlap sakti hain. Exact pixel-mask definitions original UCI variable page mein hain.')
table(['Feature(s)','Region / official description ka plain-language summary'],[
['Max1R13_1','Right canthus point se face centerline ki taraf 13-pixel diameter circle ka max.'],['Max1L13_1','Left canthus ke corresponding 13-pixel circle ka max.'],['aveAllR13_1','Right canthus-side 13-pixel circle ki average reading.'],['aveAllL13_1','Left canthus-side 13-pixel circle ki average reading.'],['T_RC1','Right canthus ke 24×24 region mein highest four pixels ka average; dry/wet portions combined.'],['T_RC_Dry1','Right canthus ka dry subregion (16×24 px), highest four pixels ka average.'],['T_RC_Wet1','Right canthus ka wet subregion (8×24 px), highest four pixels ka average.'],['T_RC_Max1','Right canthus 24×24 region ka maximum.'],['T_LC1','Left canthus region ka highest-four-pixel average.'],['T_LC_Dry1','Left canthus dry region ka highest-four-pixel average.'],['T_LC_Wet1','Left canthus wet region ka highest-four-pixel average.'],['T_LC_Max1','Left canthus 13-pixel circle ka maximum.'],['RCC1, LCC1','Right aur left canthus center ke 3×3-pixel region ka average.'],['canthiMax1','Extended canthus area ka maximum temperature.'],['canthi4Max1','Extended canthus area ke hottest four pixels ka average.'],['T_FHCC1','Forehead center 3×3-pixel region ka average.'],['T_FHRC1, T_FHLC1','Forehead ke right aur left point ke 3×3-pixel region ka average.'],['T_FHBC1, T_FHTC1','Forehead ke lower/bottom aur upper/top point ka 3×3-pixel average.'],['T_FH_Max1','Extended forehead region ka maximum.'],['T_FHC_Max1','Forehead-center 3×3-pixel region ka maximum.'],['T_Max1','Poore face region ka maximum temperature.'],['T_OR1','Mouth region ke highest four pixels ka average.'],['T_OR_Max1','Mouth region ka maximum temperature.']])
para('Important: target columns `aveOralF` aur `aveOralM` ko hamesha predictor list se remove karte hain—chahe doosre target ke liye model bana rahe ho. Warna target leakage ho sakti hai. `SubjectID` bhi drop hota hai.')

para('4. Deep EDA: kya check karna hai aur kyun?','Heading 1')
table(['EDA item','Question / use'],[['Shape and schema','Rows, columns, data types expected hain? Categorical columns numeric samajh kar model na chalao.'],['Missingness','Source page “no missing” batata hai; apni loaded CSV mein phir bhi check karo. New uploads badal sakte hain.'],['Duplicates and SubjectID','Repeated row ya repeated subject hai? Agar ek subject ki multiple rows ho, random split se same person train/test mein aa sakta hai. Group split use karo.'],['Target histogram / boxplot','Oral temperature ka range, skew, center aur extremes kya hain? Narrow range R² ko affect karta hai.'],['Feature histogram / boxplot','Room, distance aur facial readings ki scale/skew/extremes samjho.'],['Correlation heatmap','Thermal readings ke beech linear association dekho; target ke saath rough association bhi.'],['Top correlated pairs','Redundant features locate karo; OLS coefficients potentially unstable ho sakte hain.'],['Feature-vs-target plot','Linear trend, nonlinear shape, outliers aur overlap visually inspect karo.'],['IQR outlier flags','Unusual values ko review karo. Flag matlab delete nahi; pehle measurement validity jaancho.'],['Group summaries','Gender/Age ke group counts and target averages ko descriptive taur par dekho. Tiny groups unreliable ho sakte hain.']])
para('Correlation ka sahi interpretation','Heading 2')
para('Highly correlated predictors ka matlab hai ke wo kuch similar information carry karte hain. Linear Regression mein individual coefficient signs/magnitudes unstable ho sakte hain; ek feature set mein coefficient badal sakta hai jab correlated peer add/remove ho. Prediction accuracy kabhi similar reh sakti hai. Correlation Adjusted R² ko “perfect” nahi banati, aur correlation causation bhi prove nahi karti.')
para('Optional improvement: correlation/VIF-based feature removal ya Ridge/Lasso ko sirf training folds ke andar evaluate karo. Feature selection test set dekh kar nahi karni. Is project ke main model comparison mein same full predictor set use hota hai taaki comparison transparent rahe.')

para('5. Data cleaning, X/y aur leakage','Heading 1')
para('Is official CSV mein features numeric/categorical already parse hote hain aur target continuous hai. Is downloaded copy mein `Distance` column ke do blanks hain. App numeric/categorical type infer karta hai, median/most-frequent imputer rakhta hai, taaki ye blanks aur compatible uploaded data ke gaps training-only values se handle hon.')
bullets(['X = predictors: demographic, environment and facial thermal features.','y = selected target: `aveOralF` or `aveOralM`.','Drop SubjectID and both oral targets from X.','Split records into train and test first.','Fit imputers, StandardScaler and OneHotEncoder only on the training fold, using scikit-learn Pipeline/ColumnTransformer.'])
para('Leakage tab hoti hai jab model training mein aisi information use kare jo actual prediction waqt available nahi hogi, ya test data preprocessing/feature selection mein leak ho. Pipeline fold ke andar preprocessors fit karta hai. Dono oral-temperature targets predictor se remove karna especially zaroori hai.')

para('6. Teen models kya karte hain?','Heading 1')
table(['Model','Simple explanation','Kya observe karein'],[['Linear Regression','Features ke weighted sum se continuous temperature estimate karta hai.','Interpretable baseline; linear/additive relation assume karta hai. Correlated predictors coefficient interpretation ko mushkil banate hain.'],['Decision Tree Regressor','Feature thresholds ke through data ko regions mein split karta hai; leaf mein average value deta hai.','Nonlinear pattern pakad sakta hai; deep tree overfit kar sakta hai. Demo max_depth=5, min_samples_leaf=8 se control karta hai.'],['Random Forest Regressor','Multiple randomized trees fit karke unki predictions average karta hai.','Variance kam kar sakta hai aur nonlinearities capture karta hai; interpretation aur effective complexity mushkil hoti hai.']])
para('Train/test split fixed seed ke saath 80/20 default hai. Models ko same split aur feature set milta hai. 5-fold shuffled cross-validation sirf training partition par hoti hai; CV R² mean se ranking hoti hai. Held-out test set final unseen check ke liye bachta hai.')

para('7. R², Adjusted R² aur error units','Heading 1')
table(['Metric','Formula / matlab','Interpretation'],[['R²','1 − SSE/SST. Target ke variation ka kitna hissa model se explain hota hai.','1 best; 0 training/test mean jitna; negative ho sakta hai, matlab mean baseline se worse. Test R² main generalization metric.'],['Adjusted R²','1 − (1−R²)(n−1)/(n−p−1).','n rows; p predictors. Extra predictor penalty deta hai. Ordinary use linear-model parameter assumptions se linked hai.'],['MAE','Mean absolute(predicted − actual).','Average absolute miss in °C; easy to explain. Lower is better.'],['RMSE','Square root of mean squared error.','°C units mein; large errors ko zyada weight karta hai. Lower is better.'],['CV R² mean/std','Training set par 5 folds ke R² ka average/spread.','Ek split ke luck par kam dependent estimate; fold spread stability ka signal hai.']])
para('Adjusted R² ki important limitation','Heading 2')
para('Classical Adjusted R² linear regression mein model parameters ki count se degrees-of-freedom correction karta hai. Decision Tree aur Random Forest ka complexity sirf input feature count nahi hota—tree depth, leaves, splits, ensemble structure bhi matter karte hain. Isliye app tree/forest ke liye encoded input-column count laga kar Adjusted R²* show karta hai, par ise sirf classroom heuristic label karta hai. Is number ko valid, fair model-selection score mat samajhna.')
para('Compare karne ka practical order: pehle CV R² mean + spread; phir held-out Test R²; phir MAE/RMSE in °C; phir train-vs-test gap and residual plot. Adjusted R² display rahega, par tree/forest ka “starred” interpretation samajhkar hi use karo. R² data range ke saath change hota hai; Celsius error business/clinical context ke bina adequate performance nahi batati.')

para('8. Challenge → project solution','Heading 1')
table(['Challenge','Kyun matter karta hai?','How project solves it'],[['Thermal features correlated hain','OLS coefficients unstable ho sakte hain.','Correlation matrix, top pairs, three model families, caveat.'],['Two target values hain','Fast aur monitor mode alag labels hain.','UI mein target select; dono targets predictors se exclude.'],['Sample size limited/narrow range','1020 subjects aur mostly normal range; high R² broad accuracy prove nahi.','CV + test; absolute error °C; scope limitation.'],['Categorical features','Age/Gender/Ethnicity numeric quantities nahi.','One-hot encoding in pipeline.'],['Models overfit kar sakte hain','Tree/forest training score high but test weak ho sakta hai.','Train/CV/test comparison, residual and prediction plots.'],['Adjusted R² overinterpret ho sakta hai','Tree complexity predictor count se nahi samajhti.','Starred heuristic flag; CV R² and error metrics primary.'],['Healthcare claims risky','Study dataset = new camera/population validation nahi.','Non-clinical disclaimer, objective carefully defined, no diagnostic language.']])

para('9. App screens aur usage','Heading 1')
table(['Screen','Kya dikhta hai / kisliye'],[['Overview','Target distribution, mean/count/schema; basic dataset sanity.'],['Deep EDA','Data quality, histograms, correlations, target associations, IQR flags, demographic summaries.'],['Model comparison','Model metric table, bar comparison, residual spread, actual-vs-predicted. Export CSV/model.'],['Learn','Objective, challenges, flow aur project reasoning.']])
para('Sidebar se target mode, test split percentage aur random seed badal sakte ho. Compatible CSV upload karoge to column names/features aur selected target same honi chahiye. Report karte waqt seed and split value likho.')

para('10. GitHub-ready delivery aur citations','Heading 1')
para('Repo folder mein `app.py`, `README.md`, `requirements.txt`, `.streamlit/config.toml`, `data/infrared_thermography_temperature.csv`, `make_guide.py` aur Word guide hain. Setup ke liye virtual environment banao, dependencies install karo, `streamlit run app.py` chalao. Repo mein personal/clinical records, virtual env, secrets ya private data commit mat karo.')
para('Citation 1 — UCI record: Wang, Q., Zhou, Y., Ghassemi, P., McBride, D., Casamento, J. P., & Pfefer, T. J. (2021). Infrared Thermography Temperature [Dataset]. UCI Machine Learning Repository. https://doi.org/10.13026/9ay4-2c37')
para('Citation 2 — PhysioNet data: Wang, Q., Zhou, Y., Ghassemi, P., Chenna, D., Chen, M., Casamento, J., Pfefer, J., & McBride, D. (2023). Facial and oral temperature data from a large set of human subject volunteers (Version 1.0.0). PhysioNet. https://doi.org/10.13026/3bhc-9065')
para('Citation 3 — study context: Wang, Q., Zhou, Y., Ghassemi, P., McBride, D., Casamento, J. P., & Pfefer, T. J. (2022). Infrared Thermography for Measuring Elevated Body Temperature: Clinical Accuracy, Calibration, and Evaluation. Sensors, 22(1), 215. https://doi.org/10.3390/s22010215')

para('11. Final checklist','Heading 1')
numbers(['Dataset source and citation README mein include karo.','Target `aveOralF` ya `aveOralM` clearly mention karo.','SubjectID aur dono target columns X se remove huye?','EDA mein missingness, duplicates, target range, correlations, outliers aur groups cover karo.','Categoricals one-hot, numeric pipeline transforms training folds ke andar fit huye?','Train/CV/test results alag report karo; test ko model selection ke liye use mat karo.','R² ke saath MAE/RMSE Celsius mein do. Adjusted R²* tree/forest par caveat do.','High train score vs low test score ho to overfit investigate karo.','Conclusion ko dataset/device/protocol scope tak limit rakho.','Project ko clinical tool ya diagnostic device mat bolo.'])
para('Further reading','Heading 2')
para('UCI record: https://archive.ics.uci.edu/dataset/925 . PhysioNet dataset and license/citations: https://physionet.org/content/face-oral-temp-data/1.0.0/ . Original study: https://doi.org/10.3390/s22010215 .')

for x in doc.paragraphs:
 if x.style.name.startswith('Heading'):x.paragraph_format.keep_with_next=True
props=doc.core_properties;props.title='ThermoSense Learner Guide';props.subject='Infrared thermography oral temperature regression';props.author='ThermoSense Learning Project'
doc.save(OUT);print(OUT)
