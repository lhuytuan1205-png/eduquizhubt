let questions = [];

let selectedFile = "";



// ======================
// LOAD FILE JSON
// ======================

function loadQuestionFile(){


    selectedFile =
    document.getElementById(
        "questionFile"
    ).value;



    fetch(
        "/load/" + selectedFile
    )


    .then(res=>{


        if(!res.ok){

            throw new Error(
                "Không tìm thấy file"
            );

        }


        return res.json();


    })



    .then(data=>{


        questions = data;



        console.log(
            "Đã tải:",
            selectedFile,

            questions.length,

            "câu"

        );



    })



    .catch(err=>{


        console.log(err);


    });



}




document
.getElementById(
"questionFile"
)
.addEventListener(
"change",
loadQuestionFile
);



loadQuestionFile();





// ======================
// ĐẢO
// ======================


function shuffle(array){


    return array.sort(
        ()=>Math.random()-0.5
    );


}







// ======================
// BẮT ĐẦU
// ======================


function startQuiz(){



    let exam =

    JSON.parse(

        JSON.stringify(
            questions
        )

    );





    let shuffleQ =

    document.getElementById(
        "shuffleQuestion"
    ).checked;




    let shuffleA =

    document.getElementById(
        "shuffleAnswer"
    ).checked;






    if(shuffleQ){


        exam = shuffle(exam);


    }





   if(shuffleA){


        exam = exam.map(q=>{


            let arr = q.options.map(
                (text,index)=>({

                    text:text,

                    oldIndex:index

                })
            );



            arr = shuffle(arr);



            let newAnswer =

            arr.findIndex(
                item =>
                item.oldIndex === q.answer
            );



            return {


                ...q,


                options:

                arr.map(
                    item =>
                    item.text
                ),



                answer:newAnswer



            };


        });


    }





    localStorage.setItem(

        "quizData",

        JSON.stringify(
            exam
        )

    );





    window.location.href="/quiz";


}