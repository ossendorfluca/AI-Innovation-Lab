**Problem Statement:**

- Starting Point: Patient needs a CT examination, they arrive in the hospital/radiology waiting room (they were diagnosed to need CT scan and have previously registered themselves in the radiology department)  
- Problem: medical staff need to answer all **technical/organizational** (non-medical) questions about the scan \-\> a lot of time can be saved by answering them via chatbot  
- Why our system & not asking google/AI? Trustworthiness, reliable information

**Requirements:**

**functional**

- ability to answer patient’s questions   
- ability to switch languages  
- show educational info on how CTs work  
- reset after each patient  
- get feedback for product development  
- store relevant data for liability/troubleshooting/product development  
- privacy for asked questions & information that is put in  
- option to ask questions after the exam, explanation what happens after the scan  
- after every patient session it should reset the system and remove personal data

**quality**

- information should be trustworthy (should come from selected PDFs)  
- user-friendliness\! (voice support?)  
- no medical information \-\> as soon as medical questions arise, it escalates to medical staff  
- should include up-to date information & regulations  
- fast  
- simple language, broken-down information, understandable  
- referral to medical and technical staff  
- if we have time or as a future feature: child-friendly/elderly-friendly version  
- shouldn’t just be a chatbot \-\> starting point could be an explanatory video/image

**Solution:**

- starting point: patient comes in, registers at the front desk, receives an ipad from staff  
- starting screen: select language, greeting by smart companion  
- first choice: do you have specific questions or do you want general information about the scan?  
- if they select general information, they get a summary of what CT is, what they need to do to prepare for it  
- if they select “specific questions” they get redirected to the chatbot  
- for the chatbot, the first option will be to input some data for a more personalized experience (questions in a form), they can be skipped  
- chatbot (for medical questions, they are escalated to medical staff)  
- button “I will enter the examination now” \-\> screen that companion is waiting for you in the changing room  
- afterexamination, any more questions? Feedback for the companion?

**Technical Implementation:**

- LLM for chatbot (local or cloud API?), RAG System with CT information data  
- UI   
- informational/explanatory part (video/images/…)  
- separate model to classify the question (medical or technical, does it need to be escalated)  
- storage for RAG data  
- storage for input/session data about the patient  
- logs for analysis  
- UI for logs  
- hardware

**Questions in the form**

- age  
- gender  
- height & weight  
- body part to be scanned?  
- fear of enclosed spaces (claustrophobic)?

**Executive Review 1 – Problem & Customer Validation**

Show that you understand the problem you are trying to solve.

Be prepared to explain:

* Who is the customer or end user, and what problem do they face?  
  * customer: SIEMENS Healthineers  
  * problem: want to sell CT machine and need fun/cool/flashy feature to sell it  
  * by proxy customer: hospital/radiology practice  
  * problem: too little, understaffed, many patients with many repeating questions  
  * end user: patient getting CT  
  * problem: staff doesn’t have enough time, boring wait times, wants more information/is curious about procedure  
* Why is this problem relevant?  
  * humans are getting older and older \-\> more patients in hospital, less staff  
  * medical imaging is getting more accessible to more people \-\> more people have questions  
  * reliable/trustworthy/certified information is gaining in value and can be hard to find  
  * educating patients alleviates their fears   
* What is your proposed AI solution, and how could it create value?  
* What assumptions still need to be validated?  
  * GDPR Regulations for personal data  
  * IPads for patients

**Executive Review 2 – Technical & Regulatory Feasibility**

Demonstrate that your approach is technically feasible and responsibly designed.

Be prepared to explain:

* Which technologies, AI methods and data are you using, and why?  
* What does your prototype demonstrate so far?  
* How will you evaluate its performance?  
* What technical, data protection, ethical or regulatory risks need to be considered?  
* What are the limitations of your approach?

write about decisions (ADR)

**Executive Review 3 – Business Case & Market Perspective**

Think beyond the technology and consider the potential real-world impact.

Be prepared to explain:

* What value could your solution deliver, and how might you measure it?  
* Who would benefit from it?  
* What would be needed to turn the POC into a usable solution?  
* What are the potential costs, challenges and opportunities?  
* How would you define success?

