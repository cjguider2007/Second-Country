import streamlit as st
import random

# --- Initialize Game State ---
if "game_state" not in st.session_state:
    st.session_state.game_state = {
        "year": 1,
        "legislature_cycle": 3,
        "president_cycle": 6,
        "constitution": """Commonwealth of Elon Constitution

Preamble
We, the citizens of the Commonwealth of Elon, in order to form a free, just, and enlightened society, establish equality, ensure liberty, promote education, and secure the blessings of self-governance for ourselves and future generations, do hereby ordain this Constitution.

Article I – State Identity
Name: Commonwealth of Elon
Type: Sovereign Republic
Government: Unicameral Legislature with Executive and Judiciary

Article II – Legislative Branch (General Assembly)
Type: Unicameral
Members: Elected by citizens (100 total)
Term: 3 years
Powers: Pass laws, taxes, budgets, approve treaties, oversight of executive branch

Article III – Executive Branch (President)
Role: Head of State & Government
Term: 6 years
Powers: Enforce laws, Commander-in-Chief, represent internationally
Removal: Two-thirds Assembly vote for constitutional violations

Article IV – Judiciary (Supreme Court of Elon)
Role: Interpret constitutionality
Appointment: President appoints judges with Assembly approval
Function: Protect rights, resolve disputes

Article V – Rights of Citizens
Freedom of Speech, Assembly, Right to Bear Arms, Right to Education, Equality, Privacy, Right to Petition

Article VI – Civic Duties
Participate in elections, respect rights, contribute to community

Article VII – Amendments
Proposed by: Two-thirds Assembly or 10% citizen petition
Ratification: Majority vote in referendum""",
        "factions": {},  # key: faction_name, value: dict {leader, popularity, party}
        "parties": {},   # key: party_name, value: list of faction_names
        "players": {},   # key: player_name, value: faction_name
        "president": None,
        "laws_passed": [],
        "proposed_laws": [],  # list of dicts: {"law": str, "proposer": str, "votes": {player: vote}}
        "foreign_policy": {
            "trade_agreements": [],
            "alliances": [],
            "conflicts": []
        }
    }

game_state = st.session_state.game_state

# --- Tabs ---
tab_overview, tab_legislature, tab_factions, tab_president, tab_foreign, tab_map, tab_events, tab_constitution = st.tabs(
    ["Overview","Legislature","Factions & Parties","Presidential Election","Foreign Policy","Regional Map","Events","Constitution"]
)

# --- Overview Tab ---
with tab_overview:
    st.header("🏛 Commonwealth of Elon")
    st.write(f"Year: {game_state['year']}")
    st.write(f"Current President: {game_state['president'] if game_state['president'] else 'None'}")
    st.subheader("Laws Passed:")
    st.write(game_state["laws_passed"])
    st.subheader("Parties & Factions")
    for party, factions in game_state["parties"].items():
        st.write(f"Party: {party} | Factions: {factions}")

# --- Legislature Tab ---
with tab_legislature:
    st.header("🏛 General Assembly")
    st.write(f"Elections every {game_state['legislature_cycle']} years")
    
    st.subheader("Factions Popularity")
    for name, data in game_state["factions"].items():
        st.progress(data["popularity"]/100, text=f"{name} ({data['popularity']}%)")
    
    st.subheader("Propose a Law")
    law = st.text_input("Law Text")
    proposer_faction = st.selectbox("Proposing Faction", list(game_state["factions"].keys()))
    if st.button("Propose Law"):
        if law:
            # Add law to proposed_laws
            game_state["proposed_laws"].append({
                "law": law,
                "proposer": proposer_faction,
                "votes": {}  # player_name -> Yes/No
            })
            st.success("Law proposed!")

    st.subheader("Vote on Proposed Laws")
    for idx, prop in enumerate(game_state["proposed_laws"]):
        st.write(f"**{prop['law']}** (Proposed by {prop['proposer']})")
        for player in game_state["players"].keys():
            if player not in prop["votes"]:
                vote = st.radio(f"{player}'s vote", ["Yes", "No"], key=f"{idx}_{player}")
                if st.button(f"Submit Vote for {player}", key=f"submit_{idx}_{player}"):
                    prop["votes"][player] = vote
                    st.success(f"{player} voted {vote}")

    # Resolve votes
    for prop in game_state["proposed_laws"][:]:  # copy of list to allow removal
        if len(prop["votes"]) == len(game_state["players"]):
            yes_votes = sum(1 for v in prop["votes"].values() if v == "Yes")
            no_votes = sum(1 for v in prop["votes"].values() if v == "No")
            if yes_votes > no_votes:
                game_state["laws_passed"].append(f"{prop['law']} (Proposed by {prop['proposer']})")
                # Adjust faction popularity
                for faction_name, faction_data in game_state["factions"].items():
                    if faction_name == prop["proposer"]:
                        faction_data["popularity"] = min(100, faction_data["popularity"] + random.randint(1,5))
                    else:
                        faction_data["popularity"] = max(0, faction_data["popularity"] - random.randint(0,3))
                st.success(f"Law passed: {prop['law']}")
            else:
                st.warning(f"Law failed: {prop['law']}")
            game_state["proposed_laws"].remove(prop)

# --- Factions & Parties Tab ---
with tab_factions:
    st.header("⚖ Factions & Parties")
    st.subheader("Current Factions")
    for name, data in game_state["factions"].items():
        st.write(f"Faction: {name} | Leader: {data['leader']} | Popularity: {data['popularity']}% | Party: {data['party']}")
    
    st.subheader("Create Your Faction & Join/Create a Party")
    player_name = st.text_input("Your Player Name")
    new_faction_name = st.text_input("Faction Name")
    party_name = st.text_input("Party Name to Join/Create")
    if st.button("Create Faction and Join Party"):
        if player_name and new_faction_name and party_name:
            # Create player-led faction
            game_state["factions"][new_faction_name] = {
                "leader": player_name,
                "popularity": 50,
                "party": party_name
            }
            # Assign player
            game_state["players"][player_name] = new_faction_name
            # Add faction to party
            if party_name not in game_state["parties"]:
                game_state["parties"][party_name] = []
            game_state["parties"][party_name].append(new_faction_name)
            st.success(f"Faction {new_faction_name} created and joined party {party_name}")

# --- Presidential Election Tab ---
with tab_president:
    st.header("🇨🇳 Presidential Election")
    if st.button("Hold Presidential Election"):
        votes = {}
        # Players vote for any faction candidate (simple simulation)
        for player, faction in game_state["players"].items():
            vote = random.choice(list(game_state["factions"].keys()))
            votes[vote] = votes.get(vote, 0) + 1
        winner = max(votes, key=votes.get)
        game_state["president"] = winner
        st.success(f"{winner} is elected President!")

# --- Foreign Policy Tab ---
with tab_foreign:
    st.header("🌐 Foreign Policy")
    st.subheader("Agreements")
    st.write("Trade Agreements:", game_state["foreign_policy"]["trade_agreements"])
    st.write("Alliances:", game_state["foreign_policy"]["alliances"])
    st.write("Conflicts:", game_state["foreign_policy"]["conflicts"])
    
    new_trade = st.text_input("Propose Trade Agreement")
    if st.button("Add Trade Agreement"):
        if new_trade:
            game_state["foreign_policy"]["trade_agreements"].append(new_trade)
            st.success("Trade agreement added!")

# --- Map Tab ---
with tab_map:
    st.header("🗺 International Map")
    st.write("Foreign policy interactions are shown here.")
    st.write("Countries, alliances, and conflicts would be displayed visually in a real implementation.")

# --- Events Tab ---
with tab_events:
    st.header("📅 Events")
    st.write("Events impacting factions, elections, or foreign policy appear here.")

# --- Constitution Tab (Read-only) ---
with tab_constitution:
    st.header("📜 Commonwealth of Elon Constitution")
    st.text_area("Constitution (Read-Only)", game_state["constitution"], height=600, disabled=True)
