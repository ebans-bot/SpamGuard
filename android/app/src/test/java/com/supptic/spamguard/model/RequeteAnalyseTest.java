package com.supptic.spamguard.model;

import static org.junit.Assert.assertEquals;

import com.google.gson.Gson;
import org.junit.Test;

public class RequeteAnalyseTest {
    @Test
    public void gsonSerialiseLeTexteEtLaLangueSousLesNomsAttendusParLApi() {
        String json = new Gson().toJson(new RequeteAnalyse("Message à vérifier"));

        assertEquals("{\"texte\":\"Message à vérifier\",\"langue\":\"en\"}", json);
    }
}
