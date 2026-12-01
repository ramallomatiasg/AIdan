"""Baja los datos de P91-P92 a .cache_p91/.cache_p92 (Yahoo ajustado). P90 reusa .cache_p86. Solo descarga."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from fetch_p82_p84_cache import yahoo, show

P92 = ['EWA', 'EWC', 'EWG', 'EWH', 'EWI', 'EWJ', 'EWL', 'EWN', 'EWP', 'EWQ', 'EWS', 'EWU', 'EWD', 'EWM', 'SPY']

if __name__ == '__main__':
    for s in ['^VIX', 'SPY']:
        show('P91 ' + s, yahoo(s, '.cache_p91'))
    for s in P92:
        show('P92 ' + s, yahoo(s, '.cache_p92'))
