from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from django.utils import timezone
from django.utils.timezone import now
from django.urls import reverse
import mimetypes
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, Http404
import pandas as pd
from nomnomtrack.forms import *
from nomnomtrack.models import *
import csv
import json
from django.http import JsonResponse
from django.db import transaction
from django.core.exceptions import ObjectDoesNotExist
from datetime import datetime, timedelta
from django.utils.timezone import localtime
import random


csv_path = "nomnomtrack/static/nomnomtrack/calories.csv"
recipe_path = "nomnomtrack/static/nomnomtrack/recipe.csv"

import re
from fractions import Fraction
import csv
import ast
from rapidfuzz import process, fuzz

UNITS = {
    'tsp': 5,
    'teaspoon': 5,
    'teaspoons': 5,
    'tbsp': 15,
    'tablespoon': 15,
    'tablespoons': 15,
    'cup': 240,
    'cups': 240,
    'oz': 28.35,
    'ounce': 28.35,
    'ounces': 28.35,
    'lb': 453.6,
    'lbs': 453.6,
    'pound': 453.6,
    'pounds': 453.6
}

DESCRIPTIVE_KEYWORDS = [
    'coarsely', 'grated', 'minced', 'chopped', 'fresh', 'freshly', 'ground',
    'plus more', 'optional', 'to taste', 'divided', 'fine', 'finely'
]

def parse_quantity(qty_str):
    try:
        if ' ' in qty_str:
            whole, frac = qty_str.split()
            return float(whole) + float(Fraction(frac))
        else:
            return float(Fraction(qty_str))
    except:
        return None


def find_best_match(input_name, dataset):
    match = process.extractOne(input_name, dataset, scorer=fuzz.ratio, score_cutoff=30)
    return match[0] if match else 'NO_NAME_FOUND'

def clean_food_name(raw_name, dataset):
    name = raw_name.lower()
    for word in DESCRIPTIVE_KEYWORDS:
        name = name.replace(word, '')
    name = re.sub(r'\s+', ' ', name).strip()
    best_match = find_best_match(name, dataset)
    return best_match

def normalize_fractions(text):
    text = text.replace("⁄", "/")
    replacements = {
        "½": "1/2",
        "¼": "1/4",
        "¾": "3/4",
        "⅓": "1/3",
        "⅔": "2/3",
        "⅛": "1/8",
        "⅜": "3/8",
        "⅝": "5/8",
        "⅞": "7/8"
    }
    for unicode_frac, ascii_frac in replacements.items():
        text = text.replace(unicode_frac, ascii_frac)
    return text

def fixes_dashes(text):
    text = text.replace("–", "-").replace("—", "-")
    def replace_range(match):
        start = float(match.group(1))
        end = float(match.group(2))
        avg = round((start + end) / 2)
        return str(avg)
    text = re.sub(r'(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)', replace_range, text)
    text = re.sub(r'(\d)-(?=[a-zA-Z])', r'\1 ', text)
    return text


def convert_ingredient_list(ingredient_list, dataset):
    results = []
    for raw in ingredient_list:
        text = normalize_fractions(raw.lower().replace('.', '')).strip()
        text = fixes_dashes(text)
        if not re.match(r'^(\d+|\d+\s+\d+/\d+|\d+/\d+|½|¼|¾)', text):
            text = "1 " + text
        match = re.match(r'(\d+\s+\d+/\d+|\d+/\d+|\d+|½|¼|¾)\s*(\w+)?\s+(.*)', text)
        if not match:
            continue
        qty_str, unit, food = match.groups()
        quantity = parse_quantity(qty_str)
        if quantity is None:
            continue
        unit = (unit or '').lower()
        if unit in UNITS:
            amount = round(quantity * UNITS[unit] / 100, 2)
        else:
            amount = round(quantity, 2)
            food = f"{unit} {food}" if unit else food
        cleaned_food = clean_food_name(food, dataset)
        results.append({
            'name': cleaned_food,
            'quantity': amount
        })
    return results

def string_to_list(ingredient_string):
    try:
        return ast.literal_eval(ingredient_string)
    except Exception:
        return []








# Create your views here.
def login_action(request):
    dataset = []
    if not Food.objects.exists():
        with transaction.atomic():
            with open(csv_path, newline='', encoding='utf-8') as csvfile:
                reader = csv.reader(csvfile)
                next(reader)
                foods = []
                seen = set()
                for row in reader:
                    name = row[1].strip().lower()
                    if name not in seen:
                        seen.add(name)
                        dataset.append(name)
                        calories = int(row[3].split(" ")[0])
                        temp = row[2].strip().lower()
                        if temp.endswith("ml"):
                            solid_or_liquid = "ml"
                        else:
                            solid_or_liquid = "g"
                        foods.append(Food(name=row[1], calories=calories, solid_or_liquid=solid_or_liquid))

                Food.objects.bulk_create(foods, ignore_conflicts=True)

    if not Recipe.objects.exists():
        with transaction.atomic():
            if not Recipe.objects.exists():
                with open(recipe_path, newline='', encoding='utf-8') as csvfile:
                    reader = csv.reader(csvfile)
                    next(reader)
                    recipes = [
                        Recipe(name=row[1], ingredients=row[5], instructions=row[3], converted_ingredients=convert_ingredient_list(string_to_list(row[5]), dataset))
                        for row in reader
                    ]
                    Recipe.objects.bulk_create(recipes, ignore_conflicts=True)
    context = {}
    


    # Just display the registration form if this is a GET request.
    if request.method == 'GET':
        context['form'] = LoginForm()
        return render(request, 'nomnomtrack/login.html', context)

    # Creates a bound form from the request POST parameters
    # And makes the form available in the request context dictionary.
    form = LoginForm(request.POST)

    # Validates the form.
    if not form.is_valid():
        context['form'] = form
        return render(request, 'nomnomtrack/login.html', context)

    new_user = authenticate(username=form.cleaned_data['username'],
                            password=form.cleaned_data['password'])

    login(request, new_user)
    return redirect(reverse('home'))


def register(request): 
    context = {}

    # Just display the registration form if this is a GET request.
    if request.method == 'GET':
        # initialize a new form object (unbound form)
        context['form'] = RegisterForm()
        return render(request, 'nomnomtrack/register.html', context)

    # Creates a bound form from the request POST parameters
    # and makes the form available in the request context dictionary
    form = RegisterForm(request.POST)

    # Validates the form.
    if not form.is_valid():
        # the form object has errors built into it
        context['form'] = form
        return render(request, 'nomnomtrack/register.html', context)

    # At this point, the form data is valid.  Register and login the user.
    new_user = User.objects.create_user(username=form.cleaned_data['username'],
                                        password=form.cleaned_data['password1'],
                                        email=form.cleaned_data['email'],
                                        first_name=form.cleaned_data['first_name'],
                                        last_name=form.cleaned_data['last_name'])

    new_user.save()

    new_user = authenticate(username=form.cleaned_data['username'],
                            password=form.cleaned_data['password1'])

    login(request, new_user)

    return redirect(reverse('register2'))

@login_required
def register2(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)

    if (profile.calorie_goal):
        return redirect(reverse('home'))

    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile, require_goal=True)
        
        if form.is_valid():
            form.save()
            return redirect(reverse('home'))
    else:
        form = ProfileForm(instance=profile, require_goal=True)

    return render(request, "nomnomtrack/register2.html", {'form': form})







def _my_json_error_response(message, status=200):
    # You can create your JSON by constructing the string representation yourself (or just use json.dumps)
    response_json = '{"error": "' + message + '"}'
    return HttpResponse(response_json, content_type='application/json', status=status)

def food_search(request):
    query = request.GET.get("q", "")
    if query:
        foods = Food.objects.filter(name__icontains=query).values("name")
    else:
        foods = []
    return JsonResponse(list(foods), safe=False)



from configparser import ConfigParser
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG = ConfigParser()
CONFIG.read(BASE_DIR / "config.ini")



@login_required
def home(request): 
    profile = None
    if request.user.is_authenticated:
        profile = Profile.objects.get(user=request.user)

    if (not profile.calorie_goal):
        return redirect(reverse('register2'))

    context = {
        'profile': profile, 
        'foods': Food.objects.all(), 
        'profiles': Profile.objects.all()
    }

    return render(request, "nomnomtrack/home.html", context)

def get_food(request):
    if not request.user.is_authenticated:
        return _my_json_error_response("You must be logged in to do this operation", status=401)

    response_data = []

    for item in FoodItem.objects.filter(user=request.user):
        my_item = {
            'id': item.id,
            'name': item.food.name,
            'meal': item.meal,
            'calories': item.food.calories,
            'quantity': item.quantity,
            'solid_or_liquid': item.solid_or_liquid,
            'date': str(item.date)
        }
        response_data.append(my_item)

    response_json = json.dumps(response_data)
    return HttpResponse(response_json, content_type='application/json')

def add_food_item(request):
    if not request.user.is_authenticated:
        return _my_json_error_response("You must be logged in to do this operation", status=401)

    if request.method != 'POST':
        return _my_json_error_response("You must use a POST request for this operation", status=405)

    if not 'food' in request.POST or not 'meal' in request.POST:
        return _my_json_error_response("You must enter food name and meal.", status=400)

    food_item = Food.objects.get(name=request.POST['food'])
    quantity = float(request.POST.get('quantity', 1))
    solid_or_liquid = food_item.solid_or_liquid

    new_item = FoodItem(user=request.user, date=localtime(timezone.now()).date(), food=food_item, meal=request.POST['meal'], quantity=quantity, solid_or_liquid=solid_or_liquid)
    new_item.save()

    return get_food(request)

def delete_food_item(request):
    if not request.user.is_authenticated:
        return _my_json_error_response("You must be logged in to do this operation", status=401)

    if request.method != 'POST':
        return _my_json_error_response("You must use a POST request for this operation", status=405)

    if not 'id' in request.POST:
        return _my_json_error_response("You must have id.", status=400)
    
    try:
        item = FoodItem.objects.get(id=request.POST['id'])
    except ObjectDoesNotExist:
        return _my_json_error_response(f"Item with id={request.POST['id']} does not exist.", status=404)

    item.delete()

    return get_food(request)






@login_required
def profile(request, user_id): 
    user = get_object_or_404(User, id=user_id)
    profile = get_object_or_404(Profile, user=user)

    usr_profile = get_object_or_404(Profile, user=request.user)

    if (not usr_profile.calorie_goal):
        return redirect(reverse('register2'))

    context = {
        'pf': profile,
        'usr': user,
        'profiles': Profile.objects.all(),
        'is_owner': request.user == user
    }
    return render(request, "nomnomtrack/profile.html", context)

@login_required
def edit_profile(request):
    profile = get_object_or_404(Profile, user=request.user)

    if (not profile.calorie_goal):
        return redirect(reverse('register2'))

    status = ""
    errors = ""

    if profile.profile_pic and 'profile_pic' in request.FILES:
        profile.profile_pic.delete()

    if request.method == 'POST':

        form = ProfileForm(request.POST, request.FILES, instance=profile, require_goal=False)
        
        if form.is_valid():
            form.save()
            status = "Sucessfully Updated Profile"

        if not form.is_valid():
            errors=form.errors
            
    else:
        form = ProfileForm(instance=profile, require_goal=False)

    context = {
        'form': form,
        'pf': profile,
        'profiles': Profile.objects.all(),
        'is_owner': True,
        'status': status,
        'errors': errors,
    }
    return render(request, "nomnomtrack/profile.html", context)

@login_required
def get_photo(request, user_id):
    profile = get_object_or_404(Profile, user=user_id)

    if not profile.profile_pic:
        raise Http404

    return HttpResponse(profile.profile_pic, content_type='image/png')

@login_required
def follow(request, user_id):
    user_to_follow = get_object_or_404(User, id=user_id)
    profile_to_follow = get_object_or_404(Profile, user=user_to_follow)

    profile_to_follow.followers.add(request.user)

    context = {
        'usr': user_to_follow,
        'pf': profile_to_follow,
        'profiles': Profile.objects.all(),
        'is_owner': False
    }
    return render(request, 'nomnomtrack/profile.html', context)

@login_required
def unfollow(request, user_id):
    user_to_unfollow = get_object_or_404(User, id=user_id)
    profile_to_unfollow = get_object_or_404(Profile, user=user_to_unfollow)

    profile_to_unfollow.followers.remove(request.user)

    context = {
        'usr': user_to_unfollow,
        'pf': profile_to_unfollow,
        'profiles': Profile.objects.all(),
        'is_owner': False
    }
    return render(request, 'nomnomtrack/profile.html', context)



def get_pantry(request):
    if not request.user.is_authenticated:
        return _my_json_error_response("You must be logged in to do this operation", status=401)

    response_data = []

    for item in PantryItem.objects.filter(user=request.user):
        my_item = {
            'id': item.id,
            'name': item.food.name,
            'quantity': item.quantity
        }
        response_data.append(my_item)

    response_json = json.dumps(response_data)
    return HttpResponse(response_json, content_type='application/json')


def add_pantry_item(request):
    if not request.user.is_authenticated:
        return _my_json_error_response("You must be logged in to do this operation", status=401)

    if request.method != 'POST':
        return _my_json_error_response("You must use a POST request for this operation", status=405)

    if not 'food' in request.POST:
        return _my_json_error_response("You must enter food name", status=400)


    food_item = Food.objects.get(name=request.POST['food'])
    
    new_item = PantryItem(user=request.user, food=food_item)
    new_item.save()

    return get_pantry(request)

def delete_pantry_item(request):
    if not request.user.is_authenticated:
        return _my_json_error_response("You must be logged in to do this operation", status=401)

    if request.method != 'POST':
        return _my_json_error_response("You must use a POST request for this operation", status=405)

    if not 'id' in request.POST:
        return _my_json_error_response("You must have id.", status=400)
    
    try:
        item = PantryItem.objects.get(id=request.POST['id'])
    except ObjectDoesNotExist:
        return _my_json_error_response(f"Item with id={request.POST['id']} does not exist.", status=404)

    item.delete()

    return get_pantry(request)





def recipe(request): 
    profile = get_object_or_404(Profile, user=request.user)
    if (not profile.calorie_goal):
        return redirect(reverse('register2'))
    
    user_pantry = PantryItem.objects.filter(user=request.user)
    pantry_ingredients = set(item.food.name.lower() for item in user_pantry)

    matching_recipes = []

    for recipe in Recipe.objects.all():
        recipe_ingredients = [ing.lower() for ing in recipe.ingredients.split(',')]
        
        # Check if every ingredient has a match in pantry (even partial match)
        can_make = all(
            any(pantry_item in ing for pantry_item in pantry_ingredients)
            for ing in recipe_ingredients
        )

        if can_make:
            matching_recipes.append(recipe)

    context = {
        "recipes": matching_recipes,
        'profiles': Profile.objects.all()
    }
    return render(request, "nomnomtrack/recipe.html", context)



def random_color(user_id):
    colors = ["red", "green", "blue", "orange", "purple", "cyan", "magenta", "yellow", "teal", "brown", "pink"]
    return colors[(user_id - 1) % 11]

@login_required
def social(request):
    profile = get_object_or_404(Profile, user=request.user)
    if (not profile.calorie_goal):
        return redirect(reverse('register2'))
    
    datasets = []

    # Find the most recent past Sunday
    today = datetime.now().date()
    past_sunday = today - timedelta(days=today.weekday() + 1) if today.weekday() != 6 else today

    # Map each day to the correct date of the week
    week_dates = {
        'sun': past_sunday,
        'mon': past_sunday + timedelta(days=1),
        'tue': past_sunday + timedelta(days=2),
        'wed': past_sunday + timedelta(days=3),
        'thu': past_sunday + timedelta(days=4),
        'fri': past_sunday + timedelta(days=5),
        'sat': past_sunday + timedelta(days=6),
    }

    myprofile = get_object_or_404(Profile, user=request.user)
    profiles_to_show = [myprofile] + list(request.user.following.all())

    for profile in profiles_to_show:
        user = profile.user  # Get the actual User instance

        calories_by_day = {
            'sun': 0, 'mon': 0, 'tue': 0, 'wed': 0,
            'thu': 0, 'fri': 0, 'sat': 0
        }

        user_food_items = FoodItem.objects.filter(user=user, date__range=(past_sunday, past_sunday + timedelta(days=6)))

        for food_item in user_food_items:
            for day, date in week_dates.items():
                if food_item.date == date:
                    calories_by_day[day] += food_item.food.calories * food_item.quantity
                    break

        data = [
            calories_by_day['sun'], calories_by_day['mon'], calories_by_day['tue'],
            calories_by_day['wed'], calories_by_day['thu'], calories_by_day['fri'],
            calories_by_day['sat'],
        ]

        datasets.append({
            'label': f"{user.first_name} {user.last_name}",
            'data': data,
            'borderColor': random_color(profile.user.id),
            'fill': False,
            'tension': 0
        })

    context = {
        "profiles": Profile.objects.all(),
        "datasets": json.dumps(datasets),
    }
    return render(request, "nomnomtrack/social.html", context)


@login_required
def logout_action(request):
    logout(request)
    return redirect(reverse('login'))

from django.views.decorators.csrf import csrf_exempt


def changes(name, quantity):
    if 'butter' in name:
        return "0.1"
    elif 'black pepper' in name:
        return "0.1"
    else:
        return quantity

# @csrf_exempt
def eat_recipe(request):
    if not request.user.is_authenticated:
        return JsonResponse({'success': False, 'error': 'Unauthorized'}, status=401)

    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'POST required'}, status=405)

    try:
        data = json.loads(request.body)
        ingredients = data.get('recipe_id')
        meal = data.get('meal', 'breakfast')  # Default to breakfast
    except (Recipe.DoesNotExist, json.JSONDecodeError, KeyError, TypeError) as e:
        return JsonResponse({'success': False, 'error': f'Invalid data: {e}'}, status=400)
    added_items = 0
    for ing in string_to_list(ingredients):
        name = ing['name']
        quantity = ing.get('quantity', 1.0)
        new_quantity = changes(name, quantity)
        try:
            food = Food.objects.get(name__iexact=name)
            FoodItem.objects.create(
                user=request.user,
                food=food,
                quantity=new_quantity,
                meal=meal,
                date=now().date(),
                solid_or_liquid = 'g'
            )
            added_items += 1
        except Food.DoesNotExist:
            continue  # skip foods not found

    return JsonResponse({'success': True, 'added': added_items})

