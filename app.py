961
962
963
964
965
966
967
968
969
970
971
972
973
974
975
976
977
978
979
980
981
982
983
984
985
986
987
988
989
990
991
992
993
994
995
996
997
998
999
1000
1001
1002
1003
1004
1005
1006
1007
1008
1009
1010
1011
1012
1013
1014
1015
1016
1017
1018
1019
1020
1021
1022
1023
1024
1025
1026
1027
1028
1029
1030
1031
1032
1033
1034
1035
1036
1037
1038
1039
1040
1041
1042
1043
1044
1045
1046
1047
1048
1049
1050
1051
1052
1053
1054
1055
1056
1057
1058
1059
1060
1061
1062
1063
1064
1065
1066
1067
1068
1069
1070
1071
1072
1073
1074
1075
1076
1077
1078
1079
1080
1081
1082
                ):
                    database.remove_api_favorit(api_id)
                    st.session_state["favoriten_preise"].pop(
                        api_id, None
                    )
                    st.rerun()

    else:
        st.info(
            "Noch keine Live-Tankstellen als Favorit gespeichert."
        )

    st.divider()

    st.subheader(
        "💾 Deine selbst gespeicherten Tankstellen"
    )

    eigene_favoriten = [
        t for t in tankstellen
        if t["id"] in favoriten
    ]

    if eigene_favoriten:

        for t in eigene_favoriten:

            with st.container(border=True):

                st.subheader(t["name"])
                st.write(f"📍 Ort: {t['ort']}")

                st.metric(
                    "Gespeicherter Preis",
                    f"{t[kraftstoff]:.3f} €"
                )

                if st.button(
                    "Aus Favoriten entfernen",
                    key=f"eigener_fav_{t['id']}"
                ):
                    database.remove_favorit(t["id"])
                    st.rerun()

    else:
        st.info(
            "Noch keine eigenen Favoriten gespeichert."
        )


# ==========================================
# TANKSTELLE HINZUFÜGEN
# ==========================================

elif seite == "Tankstelle hinzufügen":

    st.title("➕ Neue Tankstelle hinzufügen")

    st.write(
        "Hier kannst du eine eigene Tankstelle speichern."
    )

    with st.form("tankstelle_formular"):

        name = st.text_input(
            "Name der Tankstelle"
        )

        ort = st.text_input(
            "Ort"
        )

        e10 = st.number_input(
            "E10 Preis (€)",
            min_value=0.01,
            value=1.629,
            step=0.001,
            format="%.3f"
        )

        super_preis = st.number_input(
            "Super Preis (€)",
            min_value=0.01,
            value=1.689,
            step=0.001,
            format="%.3f"
        )

        diesel = st.number_input(
            "Diesel Preis (€)",
            min_value=0.01,
            value=1.599,
            step=0.001,
            format="%.3f"
        )

        abgesendet = st.form_submit_button(
            "Tankstelle speichern"
        )

        if abgesendet:

            if name.strip() and ort.strip():

                database.add_tankstelle(
                    name.strip(),
                    ort.strip(),
                    e10,
                    super_preis,
                    diesel
                )

                st.success(
                    "Tankstelle wurde erfolgreich gespeichert!"
                )

                st.rerun()

            else:
                st.error(
                    "Bitte Name und Ort eingeben."
                )
