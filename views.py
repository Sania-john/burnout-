import json
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.db.models import Avg
from .models import BurnoutRecord

@login_required
def home(request):
    if request.method == "POST":
        try:
            sleep = float(request.POST.get('sleep', 0))
            screen = float(request.POST.get('screen', 0))
            work = float(request.POST.get('work', 0))
            stress = int(request.POST.get('stress', 0))
            energy = int(request.POST.get('energy', 0))

            # Startup Algorithm
            score = ((10 - sleep) * 2) + (work * 1.5) + (screen * 1.2) + (stress * 3) - (energy * 2)
            
            if score < 15:
                risk, color = "Low", "success"
                tips = "Optimal balance. Maintain micro-breaks every 90 mins."
                act = "Try a 15-minute strategy game or sketching."
            elif score < 30:
                risk, color = "Moderate", "warning"
                tips = "Markers rising. Implement a 'No-Screen' hour before bed."
                act = "15-minute meditation or a phone-free walk."
            else:
                risk, color = "High", "danger"
                tips = "CRITICAL: Priority recovery needed. Stop work immediately."
                act = "24-hour Digital Detox and deep sleep recovery."

            advice = {"tips": tips, "act": act, "color": color}

            BurnoutRecord.objects.create(
                user=request.user, sleep=sleep, screen=screen, work=work,
                stress=stress, energy=energy, risk_score=round(score, 1), risk_level=risk
            )
            return render(request, 'result.html', {'risk': risk, 'score': round(score, 1), 'advice': advice})
        except:
            return render(request, 'home.html', {'error': 'Invalid inputs.'})
    return render(request, 'home.html')

@login_required
def dashboard(request):
    all_records = BurnoutRecord.objects.filter(user=request.user).order_by('-date')
    chart_data = list(reversed(all_records[:10])) 
    
    dates = [r.date.strftime("%b %d") for r in chart_data]
    scores = [r.risk_score for r in chart_data]
    
    context = {
        'records': all_records,
        'dates': json.dumps(dates),
        'scores': json.dumps(scores),
        'avg_stress': round(all_records.aggregate(Avg('stress'))['stress__avg'] or 0, 1),
        'avg_sleep': round(all_records.aggregate(Avg('sleep'))['sleep__avg'] or 0, 1),
    }
    return render(request, 'dashboard.html', context)

def login_view(request):
    if request.method == "POST":
        u, p = request.POST.get('username'), request.POST.get('password')
        user = authenticate(username=u, password=p)
        if user: login(request, user); return redirect('home')
    return render(request, 'login.html')

def register_view(request):
    if request.method == "POST":
        User.objects.create_user(request.POST.get('username'), None, request.POST.get('password'))
        return redirect('login')
    return render(request, 'register.html')

def logout_view(request):
    logout(request); return redirect('login')