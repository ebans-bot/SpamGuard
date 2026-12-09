package com.supptic.spamguard.model;

import com.google.gson.annotations.SerializedName;

public class RequeteAnalyse {
    @SerializedName("texte")
    private final String texte;

    @SerializedName("langue")
    private final String langue;

    public RequeteAnalyse(String texte) {
        this(texte, "en");
    }

    public RequeteAnalyse(String texte, String langue) {
        this.texte = texte;
        this.langue = langue;
    }

    public String getTexte() {
        return texte;
    }

    public String getLangue() {
        return langue;
    }
}
