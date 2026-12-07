package com.supptic.spamguard.model;

public class RequeteAnalyse {
    private final String texte;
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
