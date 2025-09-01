from django.db import models
from django.core.validators import MinValueValidator
from django.contrib.auth.models import User

class Profile(models.Model):
    user = models.ForeignKey(User, default=None, on_delete=models.PROTECT)
    profile_pic = models.FileField(blank=True)
    followers = models.ManyToManyField(User, related_name='following', blank=True)
    calorie_goal = models.IntegerField(blank=True, null=True, validators=[MinValueValidator(0)])


class Food(models.Model):
    name = models.CharField(max_length=200)
    calories = models.IntegerField(blank=True, null=True, validators=[MinValueValidator(0)])
    solid_or_liquid = models.CharField(max_length=200, default="100g")

class Recipe(models.Model):
    name = models.CharField(max_length=200)
    ingredients = models.TextField()
    instructions = models.TextField(blank=True, default="")
    converted_ingredients = models.TextField()

    def __str__(self):
        return self.name

class PantryItem(models.Model):
    user = models.ForeignKey(User, default=None, on_delete=models.PROTECT)
    food = models.ForeignKey('Food', on_delete=models.CASCADE)
    quantity = models.FloatField(default=1)


class FoodItem(models.Model):
    MEAL_CHOICES = [
        ("Breakfast", "Breakfast"),
        ("Lunch", "Lunch"),
        ("Dinner", "Dinner"),
        ("Snack", "Snack"),
    ]

    user = models.ForeignKey(User, on_delete=models.PROTECT)
    date = models.DateField()
    food = models.ForeignKey('Food', on_delete=models.CASCADE)
    meal = models.CharField(max_length=10, choices=MEAL_CHOICES)
    quantity = models.FloatField(default=1)
    solid_or_liquid = models.CharField(max_length=2, default="g")

