package com.supptic.spamguard.model;

import static org.junit.Assert.assertEquals;

import com.google.gson.Gson;
import org.junit.Test;

public class InfosModeleTest {
    @Test
    public void gsonLitLesNomsDeChampsDuJsonApi() {
        String json = "{"
                + "\"algorithme\":\"Naive Bayes\","
                + "\"exactitude\":0.9874,"
                + "\"precision_spam\":0.9927,"
                + "\"rappel_spam\":0.9128,"
                + "\"f1_spam\":0.951,"
                + "\"nb_entrainement\":4459,"
                + "\"nb_test\":1115,"
                + "\"date_entrainement\":\"2026-12-02 18:23\"} ";
        InfosModele modele = new Gson().fromJson(json, InfosModele.class);

        assertEquals("Naive Bayes", modele.getAlgorithme());
        assertEquals(0.9874, modele.getExactitude(), 0.000001);
        assertEquals(0.9927, modele.getPrecisionSpam(), 0.000001);
        assertEquals(0.9128, modele.getRappelSpam(), 0.000001);
        assertEquals(0.951, modele.getF1Spam(), 0.000001);
        assertEquals(4459, modele.getNbEntrainement());
        assertEquals(1115, modele.getNbTest());
        assertEquals("2026-12-02 18:23", modele.getDateEntrainement());
    }
}
