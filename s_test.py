import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import kit; kit.start(); import apt; from kit import *
a=sys.argv[sys.argv.index('--')+1:]; S=apt.build(a[0]); camera(24,2.8)
V={'wide':((2.55,-4.7,.42),(.35,-.6,.12)),'left':((-.1,-4.4,.35),(1.5,-.3,.2))}
def upd(t): S['upd'](t); look(*V[a[1]],focus=(.8,-.3,.4))
run('test_'+a[0]+a[1],1,upd)
