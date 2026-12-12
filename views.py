import re
from pypdf import PdfReader
from django.shortcuts import render
from django.http import HttpResponse
from urllib.parse import urlsplit
from io import BytesIO
from reportlab.pdfgen import canvas
from PIL import Image
import pytesseract
import os
if os.path.isfile(r'C:\Program Files\Tesseract-OCR\tesseract.exe'):
    pytesseract.pytesseract.tesseract_cmd=r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def assess(message, amount, method, interview, url="", email=""):
    rules=[(r'registration fee|security deposit|processing fee|joining fee|training fee',25,'Upfront fee language'),(r'guaranteed job|guaranteed placement|100% placement',20,'Guaranteed employment claim'),(r'pay immediately|urgent|limited slots|last chance|pay now',15,'Pressure or urgency'),(r'without interview|no interview|direct selection',15,'Selection without screening'),(r'otp|share your pin|share password',30,'Possible request for sensitive credentials')]
    flags=[(weight,label) for pattern,weight,label in rules if re.search(pattern,message,re.I)]
    if amount>0: flags.append((15,'Payment requested'))
    if method=='personal': flags.append((20,'Payment to a personal account'))
    if interview=='no': flags.append((10,'No interview reported'))
    if url:
        try:
            parsed=urlsplit(url if '://' in url else 'https://'+url)
            host=parsed.hostname or ''
            if not host or '.' not in host: flags.append((10,'Unusual or incomplete URL'))
            if parsed.scheme!='https': flags.append((10,'URL does not use HTTPS'))
            if parsed.username or parsed.password: flags.append((20,'URL contains misleading user information'))
            if 'xn--' in host or host.count('-')>=3: flags.append((10,'Unusual domain spelling'))
            if host in {'bit.ly','tinyurl.com','t.co'}: flags.append((10,'Shortened URL hides destination'))
        except ValueError: flags.append((10,'Malformed URL'))
    if email:
        domain=email.rpartition('@')[2].lower()
        if '@' not in email or '.' not in domain: flags.append((10,'Malformed email address'))
        elif domain in {'gmail.com','yahoo.com','outlook.com','hotmail.com'}: flags.append((10,'Free email provider: verify recruiter independently'))
    score=min(100,sum(w for w,l in flags))
    return {'score':score,'level':'High' if score>=60 else 'Moderate' if score>=30 else 'Few detected','flags':[l for w,l in flags]}

def home(request):
    result=None; error=''; history=request.session.get('history',[])
    if request.method=='POST':
        if request.POST.get('report'):
            report=request.session.get('last_result')
            if not report: return HttpResponse('Run an assessment first.',status=400)
            buf=BytesIO(); pdf=canvas.Canvas(buf)
            pdf.setFont('Helvetica-Bold',22); pdf.drawString(50,790,'TrustBeforePay | Risk assessment')
            pdf.setFont('Helvetica',14); pdf.drawString(50,750,f"Warning score: {report['score']}/100 - {report['level']}")
            y=710
            for flag in report['flags']:
                pdf.drawString(50,y,'- '+flag); y-=24
            pdf.setFont('Helvetica',10)
            pdf.drawString(50,y-25,'Heuristic warning score, not proof or probability of fraud.')
            pdf.drawString(50,y-42,'Verify the employer and payment recipient independently.')
            pdf.save(); return HttpResponse(buf.getvalue(),content_type='application/pdf',headers={'Content-Disposition':'attachment; filename="TrustBeforePay-report.pdf"'})
        if request.POST.get('clear'):
            history=[]; request.session['history']=[]; request.session.pop('last_result',None)
        else:
            message=request.POST.get('message','').strip()[:10000]
            try:
                upload=request.FILES.get('offer_pdf')
                if upload:
                    if upload.size > 5*1024*1024: raise ValueError('PDF must be under 5 MB.')
                    try:
                        reader=PdfReader(upload)
                        if reader.is_encrypted or len(reader.pages)>30: raise ValueError()
                        extracted=' '.join(page.extract_text() or '' for page in reader.pages).strip()
                    except Exception:
                        raise ValueError('Cannot read PDF. Use an unencrypted text PDF with at most 30 pages.')
                    if not extracted: raise ValueError('No selectable text found. Paste the offer text manually.')
                    message=(message+' '+extracted).strip()[:10000]
                image=request.FILES.get('offer_image')
                if image:
                    if image.size>5*1024*1024: raise ValueError('Image must be under 5 MB.')
                    try:
                        with Image.open(image) as im:
                            if im.width*im.height>12000000: raise ValueError('Image too large.')
                            extracted=pytesseract.image_to_string(im.convert('RGB'),timeout=15).strip()
                    except Exception: raise ValueError('Screenshot OCR unavailable or unreadable. Install Tesseract or paste text manually.')
                    if not extracted: raise ValueError('No text detected in screenshot.')
                    message=(message+' '+extracted).strip()[:10000]
                url=request.POST.get('url','').strip()[:2048]
                email=request.POST.get('email','').strip()[:254]
                amount=float(request.POST.get('amount') or 0)
                if not 0<=amount<=1e9 or not (message or url or email): raise ValueError()
                result=assess(message,amount,request.POST.get('method'),request.POST.get('interview'),url,email)
                request.session['last_result']=result
                history=[{'score':result['score'],'level':result['level']}]+history[:4]
                request.session['history']=history
            except ValueError as exc: error=str(exc) or 'Enter an offer and a valid non-negative amount.'
    return render(request,'index.html',{'result':result,'history':history,'error':error})
