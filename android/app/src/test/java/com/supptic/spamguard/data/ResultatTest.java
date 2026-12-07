package com.supptic.spamguard.data;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertSame;

import org.junit.Test;

public class ResultatTest {
    @Test
    public void chargementNeContientNiDonneesNiErreur() {
        Resultat<String> resultat = Resultat.chargement();

        assertEquals(Resultat.Etat.CHARGEMENT, resultat.etat);
        assertNull(resultat.donnees);
        assertNull(resultat.message);
    }

    @Test
    public void succesConserveLesDonnees() {
        String donnees = "résultat";
        Resultat<String> resultat = Resultat.succes(donnees);

        assertEquals(Resultat.Etat.SUCCES, resultat.etat);
        assertSame(donnees, resultat.donnees);
        assertNull(resultat.message);
    }

    @Test
    public void erreurConserveSonMessage() {
        Resultat<String> resultat = Resultat.erreur("API indisponible");

        assertEquals(Resultat.Etat.ERREUR, resultat.etat);
        assertNull(resultat.donnees);
        assertEquals("API indisponible", resultat.message);
    }
}
