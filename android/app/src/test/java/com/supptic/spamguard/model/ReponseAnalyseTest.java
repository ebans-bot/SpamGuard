package com.supptic.spamguard.model;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

import com.google.gson.Gson;
import org.junit.Test;

public class ReponseAnalyseTest {
    private final Gson gson = new Gson();

    @Test
    public void gsonLitLesChampsDuContratApi() {
        ReponseAnalyse reponse = gson.fromJson(
                "{\"spam\":true,\"label\":\"spam\",\"probabilite_spam\":0.734}",
                ReponseAnalyse.class);

        assertTrue(reponse.isSpam());
        assertEquals("spam", reponse.getLabel());
        assertEquals(0.734, reponse.getProbabiliteSpam(), 0.000001);
    }

    @Test
    public void confianceSpamUtiliseLaProbabiliteSpam() {
        ReponseAnalyse reponse = gson.fromJson(
                "{\"spam\":true,\"label\":\"spam\",\"probabilite_spam\":0.734}",
                ReponseAnalyse.class);

        assertEquals(73, reponse.getConfiance());
    }

    @Test
    public void confianceHamUtiliseLeComplementDeLaProbabiliteSpam() {
        ReponseAnalyse reponse = gson.fromJson(
                "{\"spam\":false,\"label\":\"ham\",\"probabilite_spam\":0.1341}",
                ReponseAnalyse.class);

        assertFalse(reponse.isSpam());
        assertEquals(87, reponse.getConfiance());
    }
}
