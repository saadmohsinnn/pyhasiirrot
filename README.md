# Pyhäsiirrot

Selaimessa toimiva demo, joka auttaa kotisiivousyrityksen työnjohtoa siirtämään pyhäpäiville osuvat vakiokäynnit.

Joulun ja loppiaisen välillä 2026-2027 pyhiä on neljä arkipäivää (24.12., 25.12., 1.1. ja 6.1.). Jokaiselle niille osuvalle vakiokäynnille pitää löytää uusi aika tai käynti pitää hyvittää. Demo tekee siirtoehdotukset, kirjoittaa asiakkaalle viestiluonnoksen ja käsittelee tilanteen, jossa asiakas hylkää ehdotetun ajan.

Demo: linkki lisätään julkaisun jälkeen.

## Käynnistys omalla koneella

Testattu Python 3.13:lla.

    git clone https://github.com/saadmohsinn/pyhasiirrot.git
    cd pyhasiirrot
    python3 -m venv .venv
    source .venv/bin/activate
    python3 -m pip install -r requirements.txt
    streamlit run app.py

Testit ajetaan näin.

    python3 -m pytest -v

## Säännöt

- Siivouksia tehdään arkisin, joten pyhälle osuva käynti siirretään tai hyvitetään (Kotovan sopimusehtojen kohta 3).
- Uusi aika haetaan arkipäiviltä aikaisintaan 6 päivää ennen pyhää ja ennen asiakkaan seuraavaa vakiokäyntiä.
- Ensin tarjotaan asiakkaan omaa siivoojaa, sitten saman alueen siivoojaa. Lähin päivä voittaa, ja tasatilanteessa aikaisempi.
- Vapaat ajat jaetaan ensin kerran kuussa siivottaville, koska heille väliin jäävä käynti tarkoittaa kahden kuukauden taukoa.
- Jos aikaa ei löydy, hyvitys on käynnin osuus kuukausihinnasta (kohdat 4.2 ja 6).
- Jos asiakas hylkää ajan, se vapautetaan muille ja asiakkaalle tarjotaan seuraavaksi parasta aikaa.

## Rakenne

- `logic.py` hoitaa kaiken laskennan, eli vakiokäyntien rytmin, pyhäpäivät, vapaat ajat, siirrot, hyvitykset ja hylkäykset.
- `demodata.py` sisältää kuvitteelliset siivoojat ja asiakkaat.
- `app.py` on Streamlit-käyttöliittymä.
- `tests/test_logic.py` sisältää 14 testiä.

## Valintoja

- Laskenta on erillään käyttöliittymästä, joten sen voi testata ilman selainta.
- Viikot lasketaan kiinteästä maanantaista eikä kalenteriviikoista. Vuodessa 2026 on 53 kalenteriviikkoa, joten joka toinen viikko käyvä asiakas olisi muuten saanut siivouksen kahtena peräkkäisenä viikkona vuodenvaihteessa.
- Pyhäpäivät tulevat holidays-kirjastosta, joka tuntee myös joulu- ja juhannusaaton.

## Keskeneräistä

- Oma siivooja voittaa aina, vaikka sijainen voisi tulla viikkoja aiemmin. Oikeassa käytössä siirrolle kannattaisi asettaa enimmäisetäisyys.
- Matka-aikoja ei huomioida. Siivoojat ja asiakkaat on jaettu vain alueisiin.
- Siivoojan päivä on kaksi kiinteää aikaa (klo 8.00 ja 12.30), vaikka oikeat käynnit ovat eripituisia.
- Asiakkaan vastaus kirjataan käsin, eikä viestejä lähetetä mihinkään.
- Tila säilyy vain selaimen istunnossa, joten se nollautuu, kun sivu ladataan uudelleen.
