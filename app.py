
import streamlit as st
import pandas as pd
from rdflib import Graph, Namespace, Literal, RDF, RDFS, OWL, XSD
from rdflib.namespace import FOAF, DCTERMS
from owlrl import DeductiveClosure, OWLRL_Semantics
from datetime import date
from pathlib import Path

# ==========================================
# RDF SMART LIBRARY ONTOLOGY - KRR PROJECT
# ==========================================

st.set_page_config(
    page_title="RDF Smart Library",
    page_icon="📚",
    layout="wide"
)

st.title("📚 RDF Smart Library Ontology")
st.caption("Knowledge Representation and Reasoning | BS Artificial Intelligence")

EX = Namespace("https://example.org/smart-library/")
OUTPUT_DIR = Path("smart_library_outputs")
OUTPUT_DIR.mkdir(exist_ok=True)


# ==========================================
# CREATE RDF GRAPH AND ONTOLOGY
# ==========================================

@st.cache_resource
def create_library():

    g = Graph()

    g.bind("lib", EX)
    g.bind("rdf", RDF)
    g.bind("rdfs", RDFS)
    g.bind("owl", OWL)
    g.bind("xsd", XSD)
    g.bind("foaf", FOAF)
    g.bind("dcterms", DCTERMS)

    # OWL CLASSES

    classes = [
        EX.Book,
        EX.Author,
        EX.Category,
        EX.LibraryMember,
        EX.Loan
    ]

    for cls in classes:
        g.add((cls, RDF.type, OWL.Class))

    # OBJECT PROPERTIES

    object_properties = {
        EX.hasAuthor: (EX.Book, EX.Author),
        EX.belongsToCategory: (EX.Book, EX.Category),
        EX.hasLoan: (EX.Book, EX.Loan),
        EX.loanedBook: (EX.Loan, EX.Book),
        EX.borrowedBy: (EX.Loan, EX.LibraryMember),
        EX.hasBorrower: (EX.LibraryMember, EX.Loan)
    }

    for prop, (domain, range_) in object_properties.items():
        g.add((prop, RDF.type, OWL.ObjectProperty))
        g.add((prop, RDFS.domain, domain))
        g.add((prop, RDFS.range, range_))

    # DATATYPE PROPERTIES

    datatype_properties = {
        EX.title: (EX.Book, XSD.string),
        EX.publicationYear: (EX.Book, XSD.integer),
        EX.isbn: (EX.Book, XSD.string),
        EX.authorName: (EX.Author, XSD.string),
        EX.categoryName: (EX.Category, XSD.string),
        EX.memberName: (EX.LibraryMember, XSD.string),
        EX.loanDate: (EX.Loan, XSD.date),
        EX.returned: (EX.Loan, XSD.boolean)
    }

    for prop, (domain, range_) in datatype_properties.items():
        g.add((prop, RDF.type, OWL.DatatypeProperty))
        g.add((prop, RDFS.domain, domain))
        g.add((prop, RDFS.range, range_))

    # FUNCTIONAL PROPERTIES

    for prop in datatype_properties:
        g.add((prop, RDF.type, OWL.FunctionalProperty))

    # INVERSE PROPERTIES

    g.add((EX.hasLoan, OWL.inverseOf, EX.loanedBook))
    g.add((EX.borrowedBy, OWL.inverseOf, EX.hasBorrower))

    # DISJOINT CLASSES

    disjoint_pairs = [
        (EX.Book, EX.Author),
        (EX.Book, EX.Category),
        (EX.Book, EX.LibraryMember),
        (EX.Book, EX.Loan),
        (EX.Author, EX.Category),
        (EX.Author, EX.LibraryMember),
        (EX.Category, EX.LibraryMember)
    ]

    for first, second in disjoint_pairs:
        g.add((first, OWL.disjointWith, second))

    # CATEGORIES

    categories = {
        "artificial-intelligence": "Artificial Intelligence",
        "computer-science": "Computer Science",
        "literature": "Literature"
    }

    for key, name in categories.items():
        node = EX[key]
        g.add((node, RDF.type, EX.Category))
        g.add((node, EX.categoryName, Literal(name)))

    # AUTHORS

    authors = {
        "russell": "Stuart Russell",
        "norvig": "Peter Norvig",
        "martin": "Robert C. Martin",
        "austen": "Jane Austen"
    }

    for key, name in authors.items():
        node = EX[key]
        g.add((node, RDF.type, EX.Author))
        g.add((node, EX.authorName, Literal(name)))

    # BOOKS - DEMONSTRATION DATA

    books = [
        {
            "id": "ai-modern-approach",
            "title": "Artificial Intelligence: A Modern Approach",
            "year": 2021,
            "isbn": "9780134610993",
            "author": "russell",
            "category": "artificial-intelligence"
        },
        {
            "id": "clean-code",
            "title": "Clean Code",
            "year": 2008,
            "isbn": "9780132350884",
            "author": "martin",
            "category": "computer-science"
        },
        {
            "id": "pride-prejudice",
            "title": "Pride and Prejudice",
            "year": 1813,
            "isbn": "9780141439518",
            "author": "austen",
            "category": "literature"
        },
        {
            "id": "ai-foundations",
            "title": "Foundations of Artificial Intelligence",
            "year": 2022,
            "isbn": "9780000000001",
            "author": "norvig",
            "category": "artificial-intelligence"
        },
        {
            "id": "intro-computing",
            "title": "Introduction to Computing",
            "year": 2019,
            "isbn": "9780000000002",
            "author": "martin",
            "category": "computer-science"
        }
    ]

    for item in books:

        book = EX[item["id"]]

        g.add((book, RDF.type, EX.Book))
        g.add((book, EX.title, Literal(item["title"], datatype=XSD.string)))
        g.add((book, EX.publicationYear, Literal(item["year"], datatype=XSD.integer)))
        g.add((book, EX.isbn, Literal(item["isbn"])))
        g.add((book, EX.hasAuthor, EX[item["author"]]))
        g.add((book, EX.belongsToCategory, EX[item["category"]]))

    # LIBRARY MEMBERS

    members = {
        "member-001": "Ayesha Khan",
        "member-002": "Ali Ahmad"
    }

    for key, name in members.items():
        member = EX[key]
        g.add((member, RDF.type, EX.LibraryMember))
        g.add((member, EX.memberName, Literal(name)))

    # LOANS

    loans = [
        {
            "id": "loan-001",
            "book": "clean-code",
            "member": "member-001",
            "date": "2026-12-01",
            "returned": False
        },
        {
            "id": "loan-002",
            "book": "pride-prejudice",
            "member": "member-002",
            "date": "2026-11-20",
            "returned": True
        }
    ]

    for item in loans:

        loan = EX[item["id"]]
        book = EX[item["book"]]
        member = EX[item["member"]]

        g.add((loan, RDF.type, EX.Loan))
        g.add((loan, EX.loanedBook, book))
        g.add((loan, EX.borrowedBy, member))
        g.add((loan, EX.loanDate, Literal(item["date"], datatype=XSD.date)))
        g.add((loan, EX.returned, Literal(item["returned"], datatype=XSD.boolean)))

        g.add((book, EX.hasLoan, loan))
        g.add((member, EX.hasBorrower, loan))

    return g, books


g, books = create_library()


# ==========================================
# SPARQL QUERIES
# ==========================================

SPARQL_QUERIES = {

    "All Books": """
    PREFIX lib: <https://example.org/smart-library/>

    SELECT ?book ?title ?year
    WHERE {
        ?book a lib:Book ;
              lib:title ?title .
        OPTIONAL {
            ?book lib:publicationYear ?year .
        }
    }
    ORDER BY ?title
    """,

    "Books by Stuart Russell": """
    PREFIX lib: <https://example.org/smart-library/>

    SELECT ?title
    WHERE {
        ?book a lib:Book ;
              lib:title ?title ;
              lib:hasAuthor lib:russell .
    }
    """,

    "Artificial Intelligence Books": """
    PREFIX lib: <https://example.org/smart-library/>

    SELECT ?title
    WHERE {
        ?book a lib:Book ;
              lib:title ?title ;
              lib:belongsToCategory lib:artificial-intelligence .
    }
    """,

    "Books Published After 2020": """
    PREFIX lib: <https://example.org/smart-library/>
    PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>

    SELECT ?title ?year
    WHERE {
        ?book a lib:Book ;
              lib:title ?title ;
              lib:publicationYear ?year .
        FILTER(xsd:integer(?year) > 2020)
    }
    ORDER BY DESC(?year)
    """,

    "Borrowed Books": """
    PREFIX lib: <https://example.org/smart-library/>

    SELECT ?title ?member
    WHERE {
        ?loan a lib:Loan ;
              lib:loanedBook ?book ;
              lib:borrowedBy ?person .
        ?book lib:title ?title .
        ?person lib:memberName ?member .
    }
    """,

    "Currently Borrowed Books": """
    PREFIX lib: <https://example.org/smart-library/>

    SELECT ?title ?member
    WHERE {
        ?loan a lib:Loan ;
              lib:loanedBook ?book ;
              lib:borrowedBy ?person ;
              lib:returned false .
        ?book lib:title ?title .
        ?person lib:memberName ?member .
    }
    """,

    "Member Loan Counts": """
    PREFIX lib: <https://example.org/smart-library/>

    SELECT ?member (COUNT(?loan) AS ?loanCount)
    WHERE {
        ?person a lib:LibraryMember ;
                lib:memberName ?member .
        OPTIONAL {
            ?person lib:hasBorrower ?loan .
        }
    }
    GROUP BY ?member
    """,

    "Books Without Category": """
    PREFIX lib: <https://example.org/smart-library/>

    SELECT ?title
    WHERE {
        ?book a lib:Book ;
              lib:title ?title .
        FILTER NOT EXISTS {
            ?book lib:belongsToCategory ?category .
        }
    }
    """
}


# ==========================================
# SPARQL EXECUTION FUNCTION
# ==========================================

def run_sparql(query):

    results = g.query(query)

    rows = [
        [str(value) if value is not None else "" for value in row]
        for row in results
    ]

    columns = [str(variable) for variable in results.vars]

    return pd.DataFrame(rows, columns=columns)


# ==========================================
# DATA VALIDATION
# ==========================================

def validate_graph():

    errors = []

    for book in g.subjects(RDF.type, EX.Book):

        titles = list(g.objects(book, EX.title))
        years = list(g.objects(book, EX.publicationYear))

        if len(titles) != 1:
            errors.append(f"{book}: Missing or duplicate title")

        if len(years) != 1:
            errors.append(f"{book}: Missing or duplicate publication year")

        elif int(years[0]) < 0 or int(years[0]) > date.today().year:
            errors.append(f"{book}: Invalid publication year")

        for author in g.objects(book, EX.hasAuthor):
            if (author, RDF.type, EX.Author) not in g:
                errors.append(f"{book}: Invalid author")

        for category in g.objects(book, EX.belongsToCategory):
            if (category, RDF.type, EX.Category) not in g:
                errors.append(f"{book}: Invalid category")

    for loan in g.subjects(RDF.type, EX.Loan):

        linked_books = list(g.objects(loan, EX.loanedBook))
        linked_members = list(g.objects(loan, EX.borrowedBy))

        if len(linked_books) != 1:
            errors.append(f"{loan}: Invalid book reference")

        elif (linked_books[0], RDF.type, EX.Book) not in g:
            errors.append(f"{loan}: Referenced resource is not a book")

        if len(linked_members) != 1:
            errors.append(f"{loan}: Invalid borrower reference")

        elif (linked_members[0], RDF.type, EX.LibraryMember) not in g:
            errors.append(f"{loan}: Referenced resource is not a library member")

    return errors


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Book Collection",
        "Knowledge Graph",
        "SPARQL Queries",
        "OWL Reasoning",
        "Data Validation",
        "Test Cases",
        "Downloads"
    ]
)


# ==========================================
# DASHBOARD
# ==========================================

if page == "Dashboard":

    st.header("Project Dashboard")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("RDF Triples", len(g))
    col2.metric("Books", len(books))
    col3.metric("Authors", 4)
    col4.metric("Categories", 3)

    st.divider()

    st.subheader("Project Overview")

    st.write(
        "The RDF Smart Library Ontology is a Knowledge Representation "
        "and Reasoning project that represents books, authors, categories, "
        "library members and loans using RDF and OWL."
    )

    st.info(
        "The included catalogue and circulation records are demonstration data. "
        "They are not claimed to have been downloaded from Open Library."
    )


# ==========================================
# BOOK COLLECTION
# ==========================================

elif page == "Book Collection":

    st.header("Book Collection")

    rows = []

    for book in g.subjects(RDF.type, EX.Book):

        title = next(g.objects(book, EX.title), "")
        year = next(g.objects(book, EX.publicationYear), "")

        author_uri = next(g.objects(book, EX.hasAuthor), None)
        category_uri = next(g.objects(book, EX.belongsToCategory), None)

        author = next(g.objects(author_uri, EX.authorName), "") if author_uri else ""
        category = next(g.objects(category_uri, EX.categoryName), "") if category_uri else ""

        rows.append({
            "Title": str(title),
            "Year": str(year),
            "Author": str(author),
            "Category": str(category)
        })

    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)


# ==========================================
# KNOWLEDGE GRAPH
# ==========================================

elif page == "Knowledge Graph":

    st.header("RDF Triple Explorer")

    triple_rows = []

    for subject, predicate, obj in g:

        triple_rows.append({
            "Subject": str(subject).split("/")[-1],
            "Predicate": str(predicate).split("/")[-1],
            "Object": str(obj).split("/")[-1] if hasattr(obj, "n3") and isinstance(obj, type(subject)) else str(obj)
        })

    st.dataframe(
        pd.DataFrame(triple_rows),
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# SPARQL QUERIES
# ==========================================

elif page == "SPARQL Queries":

    st.header("SPARQL Query Interface")

    selected = st.selectbox(
        "Select a SPARQL query",
        list(SPARQL_QUERIES.keys())
    )

    st.code(SPARQL_QUERIES[selected], language="sparql")

    if st.button("Run SPARQL Query"):

        try:
            result = run_sparql(SPARQL_QUERIES[selected])

            st.success(f"Query successful. {len(result)} result(s).")

            st.dataframe(
                result,
                use_container_width=True,
                hide_index=True
            )

            result.to_csv(
                OUTPUT_DIR / "query_results.csv",
                index=False
            )

        except Exception as error:
            st.error(f"Query error: {error}")


# ==========================================
# OWL REASONING
# ==========================================

elif page == "OWL Reasoning":

    st.header("OWL-RL Reasoning")

    if st.button("Run OWL Reasoner"):

        reasoning_graph = Graph()

        for triple in g:
            reasoning_graph.add(triple)

        before = len(reasoning_graph)

        with st.spinner("Applying OWL-RL reasoning..."):
            DeductiveClosure(OWLRL_Semantics).expand(reasoning_graph)

        after = len(reasoning_graph)

        st.success("Reasoning completed successfully.")

        col1, col2, col3 = st.columns(3)

        col1.metric("Original Triples", before)
        col2.metric("After Reasoning", after)
        col3.metric("Additional Triples", after - before)

        original = set(g)
        inferred = []

        for subject, predicate, obj in reasoning_graph:

            if (subject, predicate, obj) not in original:

                inferred.append({
                    "Subject": str(subject).split("/")[-1],
                    "Predicate": str(predicate).split("/")[-1],
                    "Object": str(obj)
                })

        st.subheader("Inferred Knowledge")

        st.dataframe(
            pd.DataFrame(inferred[:100]),
            use_container_width=True,
            hide_index=True
        )

        reasoning_graph.serialize(
            destination=str(OUTPUT_DIR / "reasoned_ontology.ttl"),
            format="turtle"
        )


# ==========================================
# DATA VALIDATION
# ==========================================

elif page == "Data Validation":

    st.header("Data Validation and Consistency Checks")

    errors = validate_graph()

    if errors:

        st.error(f"{len(errors)} validation issue(s) found.")

        for error in errors:
            st.write("- " + error)

    else:

        st.success(
            "Validation passed. No application-level constraint violations found."
        )

    st.caption(
        "These are application-level checks, not a complete formal OWL 2 DL consistency proof."
    )


# ==========================================
# TEST CASES
# ==========================================

elif page == "Test Cases":

    st.header("Automated Test Cases")

    def run_tests():

        tests = []

        def check(test_id, description, condition):

            tests.append({
                "Test": test_id,
                "Description": description,
                "Status": "PASS" if condition else "FAIL"
            })

        check("TC01", "RDF graph is not empty", len(g) > 0)

        check(
            "TC02",
            "Book individual exists",
            (EX["clean-code"], RDF.type, EX.Book) in g
        )

        check(
            "TC03",
            "Book-author relationship exists",
            (EX["clean-code"], EX.hasAuthor, EX.martin) in g
        )

        check(
            "TC04",
            "Book-category relationship exists",
            (EX["clean-code"], EX.belongsToCategory, EX["computer-science"]) in g
        )

        check(
            "TC05",
            "SPARQL retrieves all books",
            len(run_sparql(SPARQL_QUERIES["All Books"])) == len(books)
        )

        check(
            "TC06",
            "Loan references book and member",
            (EX["loan-001"], EX.loanedBook, EX["clean-code"]) in g
            and
            (EX["loan-001"], EX.borrowedBy, EX["member-001"]) in g
        )

        check(
            "TC07",
            "OWL inverse property is defined",
            (EX.borrowedBy, OWL.inverseOf, EX.hasBorrower) in g
        )

        check(
            "TC08",
            "Data validation passes",
            len(validate_graph()) == 0
        )

        return pd.DataFrame(tests)

    if st.button("Run All 8 Tests"):

        test_df = run_tests()

        st.session_state["test_results"] = test_df

        test_df.to_csv(
            OUTPUT_DIR / "test_results.csv",
            index=False
        )

    if "test_results" in st.session_state:

        test_df = st.session_state["test_results"]

        st.dataframe(
            test_df,
            use_container_width=True,
            hide_index=True
        )

        passed = int((test_df["Status"] == "PASS").sum())

        st.metric("Passed Tests", f"{passed}/8")

        if passed == 8:
            st.success("All eight test cases passed.")


# ==========================================
# DOWNLOADS
# ==========================================

elif page == "Downloads":

    st.header("Download Project Files")

    ttl_path = OUTPUT_DIR / "smart_library_ontology_and_data.ttl"

    g.serialize(
        destination=str(ttl_path),
        format="turtle"
    )

    st.download_button(
        "Download Ontology (.ttl)",
        data=ttl_path.read_bytes(),
        file_name="smart_library_ontology_and_data.ttl",
        mime="text/turtle"
    )

    test_path = OUTPUT_DIR / "test_results.csv"

    if test_path.exists():

        st.download_button(
            "Download Test Results (.csv)",
            data=test_path.read_bytes(),
            file_name="test_results.csv",
            mime="text/csv"
        )

    else:

        st.info("Run the eight test cases first to generate test_results.csv.")

    st.download_button(
        "Download RDF Triples (.csv)",
        data=pd.DataFrame([
            {
                "Subject": str(s),
                "Predicate": str(p),
                "Object": str(o)
            }
            for s, p, o in g
        ]).to_csv(index=False).encode("utf-8"),
        file_name="rdf_triples.csv",
        mime="text/csv"
    )

st.sidebar.divider()
st.sidebar.caption("RDF Smart Library | KRR Final Project")
st.sidebar.caption(f"Total RDF Triples: {len(g)}")
