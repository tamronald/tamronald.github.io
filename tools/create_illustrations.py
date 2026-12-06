"""Create original SVG concept illustrations; no photos or results are implied.

Run only to restore the supplied illustrations. Edit the SVG files directly
for custom artwork; the normal site build does not overwrite them.
"""
from math import cos, sin, pi
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / 'assets/images'


def svg(body, title, height=400):
    return '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 {height}" width="640" height="{height}" role="img" aria-labelledby="title desc">
<title id="title">{title}</title><desc id="desc">Original conceptual engineering illustration. Not a schematic, simulation result, or photograph of completed hardware.</desc>
<rect width="640" height="{height}" fill="#edf2f7"/>
<g fill="none" stroke="#d8e2ec" stroke-width="1"><path d="M40 40h20m-10-10v20M580 40h20m-10-10v20M40 {bottom}h20m-10-10v20M580 {bottom}h20m-10-10v20"/></g>
{body}</svg>'''.format(height=height, title=title, bottom=height-40, body=body)


def write(name, body, title, height=400):
    target = ROOT / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(svg(body, title, height), encoding='utf-8')


# Shared neutral/navy/blue palette maintains a coherent visual language.
pins = ''.join('<path d="M{0} 169v-18M{0} 331v18M239 {1}h-18M401 {1}h18"/>'.format(258+i*21, 188+i*21) for i in range(7))
write('hardware-study.svg', '''
<rect x="62" y="76" width="516" height="350" rx="12" fill="#f8fafc" stroke="#b9cbdc" stroke-width="1.5"/>
<g fill="#edf2f7" stroke="#b9cbdc"><circle cx="82" cy="96" r="5"/><circle cx="558" cy="96" r="5"/><circle cx="82" cy="406" r="5"/><circle cx="558" cy="406" r="5"/></g>
<g stroke="#9bb5d2" stroke-width="2" fill="none" stroke-linejoin="round"><path d="M115 246h72l34-34M115 263h60l46 24M320 151V116h124v70M279 151V103H154v72M419 212h80v-63M419 287h93v58H390M280 349v35H154v-55M341 349v48h107v-25"/><path d="M301 151v-21h-95M419 233h57v51M221 233h-26v-98M419 254h108M301 349v21h-93"/></g>
<g stroke="#4d78ac" stroke-width="3">''' + pins + '''</g>
<rect x="239" y="169" width="162" height="162" rx="5" fill="#102740"/>
<rect x="252" y="182" width="136" height="136" rx="2" fill="none" stroke="#456180"/>
<circle cx="267" cy="197" r="3" fill="#95b4dc"/>
<g fill="#f8fafc" font-family="Arial,sans-serif" text-anchor="middle"><text x="320" y="246" font-size="17" letter-spacing="3">HARDWARE</text><text x="320" y="269" fill="#b2c9e4" font-size="11" letter-spacing="2">DEVICES &amp; SYSTEMS</text></g>
<rect x="105" y="175" width="96" height="36" rx="3" fill="#d6e4f5" stroke="#4d78ac"/><text x="153" y="198" text-anchor="middle" fill="#205baf" font-family="monospace" font-size="12">POWER</text>
<rect x="108" y="294" width="88" height="35" rx="3" fill="#e4ebf3" stroke="#849db7"/><text x="152" y="316" text-anchor="middle" fill="#526477" font-family="monospace" font-size="12">SENSING</text>
<rect x="451" y="298" width="81" height="47" rx="3" fill="#d6e4f5" stroke="#4d78ac"/><text x="491" y="327" text-anchor="middle" fill="#205baf" font-family="monospace" font-size="12">LOGIC</text>
<g fill="#9bb5d2"><rect x="430" y="177" width="27" height="13" rx="2"/><rect x="479" y="134" width="39" height="13" rx="2"/><rect x="187" y="127" width="16" height="23" rx="2"/><rect x="193" y="361" width="26" height="14" rx="2"/><rect x="435" y="359" width="26" height="14" rx="2"/></g>
<g fill="#f8fafc" stroke="#4d78ac" stroke-width="2"><circle cx="115" cy="246" r="4"/><circle cx="115" cy="263" r="4"/><circle cx="527" cy="254" r="5"/><circle cx="476" cy="284" r="4"/><circle cx="206" cy="130" r="4"/></g>
<g fill="#526477" font-family="monospace" font-size="10" letter-spacing="1"><text x="104" y="373">CIRCUIT DEVELOPMENT</text><text x="445" y="119">INTERFACES</text></g>''', 'Connected hardware system concept', 500)

write('projects/induction-heating.svg', '''
<g stroke="#b5c6d8" stroke-width="2" fill="none"><path d="M113 298h414M146 285V120M146 120h345M491 120v165"/></g>
<rect x="247" y="114" width="146" height="176" rx="8" fill="#dce6f0" stroke="#9ab0c7" stroke-width="2"/>
<path d="M276 120v166M299 120v166M322 120v166M345 120v166M368 120v166" stroke="#c4d3e3" stroke-width="2"/>
<g stroke="#346da8" stroke-width="6" fill="none"><path d="M194 159c0-17 249-17 249 0s-249 17-249 0M194 190c0-17 249-17 249 0s-249 17-249 0M194 221c0-17 249-17 249 0s-249 17-249 0M194 252c0-17 249-17 249 0s-249 17-249 0"/><path d="M194 159v-40h-36M443 252v48h39"/></g>
<g fill="#102740"><circle cx="158" cy="119" r="5"/><circle cx="482" cy="300" r="5"/></g>
<g stroke="#91abc7" stroke-width="2" fill="none"><path d="M291 83c-14-13 14-22 0-35M321 83c-14-13 14-22 0-35M351 83c-14-13 14-22 0-35"/></g>''', 'Induction coil and thermal storage concept')

rotor = ''
for i in range(12):
    angle = 2*pi*i/12
    x, y = 320+99*cos(angle), 195+99*sin(angle)
    rotor += '<rect x="{:.2f}" y="{:.2f}" width="36" height="24" rx="2" fill="{}" stroke="#406e9c" transform="rotate({} {} {})"/>'.format(x-18,y-12, '#326eac' if i%2 else '#bed1e7',i*30,x,y)
write('projects/axial-flux-generator.svg', '''<ellipse cx="320" cy="231" rx="163" ry="104" fill="#dbe5f0" stroke="#99afc7" stroke-width="2"/><circle cx="320" cy="195" r="145" fill="#f8fafc" stroke="#102740" stroke-width="3"/><circle cx="320" cy="195" r="121" fill="none" stroke="#c5d4e4" stroke-width="1.5"/>''' + rotor + '''<circle cx="320" cy="195" r="68" fill="#edf2f7" stroke="#90aac5" stroke-width="2"/><circle cx="320" cy="195" r="31" fill="#102740"/><circle cx="320" cy="195" r="13" fill="#bcd0e6"/><g stroke="#8fa9c5" fill="none"><path d="M129 195h31m305 0h46M320 20v30M320 341v23"/><circle cx="320" cy="195" r="54" stroke-dasharray="4 6"/></g>''', 'Axial flux generator rotor concept')

digital_pins = ''.join('<path d="M{0} 108v-20M{0} 292v20M228 {1}h-20M412 {1}h20"/>'.format(250+i*20,130+i*20) for i in range(8))
digital_tiles = ''.join('<rect x="{}" y="{}" width="24" height="24" rx="1" fill="{}"/>'.format(263+x*29,143+y*29, '#346da8' if (x+y)%3==0 else '#d3e1f1') for x in range(4) for y in range(4))
write('projects/fpga-digital-logic.svg', '''<g stroke="#9ab3ce" fill="none" stroke-width="2"><path d="M208 150h-70v-50H93M208 190H93M208 250h-60v50H93M432 150h70v-50h45M432 210h115M432 270h65v40h50M280 88V55M360 88V55M280 312v30M360 312v30"/></g><g stroke="#406e9c" stroke-width="3">''' + digital_pins + '''</g><rect x="228" y="108" width="184" height="184" rx="5" fill="#102740"/><rect x="246" y="126" width="148" height="148" fill="none" stroke="#54789f"/>''' + digital_tiles + '''<g fill="#edf2f7" stroke="#406e9c" stroke-width="2"><circle cx="93" cy="100" r="5"/><circle cx="93" cy="190" r="5"/><circle cx="93" cy="300" r="5"/><circle cx="547" cy="100" r="5"/><circle cx="547" cy="210" r="5"/><circle cx="547" cy="310" r="5"/></g>''', 'FPGA logic fabric and interfaces concept')

write('projects/pcb-design.svg', '''<rect x="113" y="74" width="414" height="248" rx="12" fill="#dce8f4" stroke="#4d78ac" stroke-width="2"/><g fill="#edf2f7" stroke="#4d78ac" stroke-width="2"><circle cx="133" cy="94" r="6"/><circle cx="507" cy="94" r="6"/><circle cx="133" cy="302" r="6"/><circle cx="507" cy="302" r="6"/></g><g stroke="#7599c0" stroke-width="3" fill="none"><path d="M155 139h95l28 28M155 159h81l42 29M155 179h61v71h65M359 168h52v-37h55M359 189h73v-38h34M359 210h102M359 230h48v46h59M310 247v43h-95v-21M330 247v57h105"/><path d="M196 95v31h75M197 301v-46h-41"/></g><rect x="276" y="153" width="85" height="96" rx="4" fill="#102740"/><g fill="#6d8eaf"><rect x="184" y="120" width="33" height="16"/><rect x="189" y="255" width="16" height="32"/><rect x="393" y="263" width="27" height="15"/><rect x="394" y="109" width="27" height="15"/></g><g fill="#f8fafc" stroke="#406e9c" stroke-width="2"><circle cx="155" cy="139" r="5"/><circle cx="155" cy="159" r="5"/><circle cx="155" cy="179" r="5"/><circle cx="466" cy="131" r="5"/><circle cx="466" cy="151" r="5"/><circle cx="466" cy="210" r="5"/><circle cx="466" cy="276" r="5"/></g><path d="M286 165h17" stroke="#9bb8d9" stroke-width="3"/>''', 'Printed circuit board layout concept')

write('projects/analog-circuit-design.svg', '''<g stroke="#dae3ed" stroke-width="1"><path d="M80 80h480M80 120h480M80 160h480M80 200h480M80 240h480M80 280h480M80 320h480M120 60v270M200 60v270M280 60v270M360 60v270M440 60v270M520 60v270"/></g><path d="M80 251c40 0 40-111 80-111s40 111 80 111 40-111 80-111 40 111 80 111 40-111 80-111 40 111 80 111" fill="none" stroke="#9ab3ce" stroke-width="2"/><rect x="223" y="98" width="199" height="203" rx="5" fill="#f8fafc" stroke="#c1d1e1" stroke-width="1.5"/><g stroke="#102740" stroke-width="3" fill="none" stroke-linejoin="round"><path d="m280 147 89 53-89 53Z"/><path d="M244 176h36M244 226h36M369 200h31M263 176v-53h118v77M263 226v49"/></g><path d="M291 178h11M291 225h11M296 220v10" stroke="#205baf" stroke-width="2"/><g fill="#205baf"><circle cx="244" cy="176" r="4"/><circle cx="244" cy="226" r="4"/><circle cx="400" cy="200" r="4"/></g>''', 'Analog amplifier and illustrative signal concept')

lattice = ''
for row in range(7):
    for col in range(9):
        x = 188 + col*30 + (15 if row%2 else 0)
        y = 104 + row*28
        lattice += '<circle cx="{}" cy="{}" r="4" fill="#205baf"/>'.format(x,y)
        if col < 8:
            lattice += '<path d="M{} {}h30"/>'.format(x,y)
        if row < 6:
            lattice += '<path d="M{} {}l{} 28"/>'.format(x,y,-15 if row%2 else 15)
write('projects/carbon-nanotube-tpv.svg', '''<path d="M183 98c47-36 211-36 260 0v187c-50 36-213 36-260 0Z" fill="#e0eaf5" stroke="#9bb1ca" stroke-width="2"/><ellipse cx="313" cy="98" rx="130" ry="28" fill="#f8fafc" stroke="#799bc0" stroke-width="2"/><g stroke="#96b1cf" stroke-width="1.5">''' + lattice + '''</g><ellipse cx="313" cy="285" rx="130" ry="28" fill="none" stroke="#799bc0" stroke-width="2"/><g stroke="#4d78ac" stroke-width="2" fill="none"><path d="M108 139c35-25 0-31 35-56M108 193c35-25 0-31 35-56M108 247c35-25 0-31 35-56"/><path d="M485 131h42M485 195h42M485 259h42"/></g><rect x="535" y="103" width="17" height="186" rx="2" fill="#102740"/><path d="M556 103v186" stroke="#7c9fc4" stroke-width="3"/>''', 'Carbon nanotube emitter and photovoltaic cell concept')

(ROOT / 'favicon.svg').write_text('''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="10" fill="#102740"/><text x="9" y="43" fill="white" font-family="Arial,sans-serif" font-size="30" font-weight="bold">RT</text><circle cx="54" cy="44" r="3" fill="#76a6e3"/></svg>''', encoding='utf-8')
print('Created seven original concept illustrations and a favicon.')
